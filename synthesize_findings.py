#!/usr/bin/env python3
"""Evidence digest builder: corpus.json + excerpts.json -> syntheses.json (+ docs/syntheses.js).

For each of the ten PQC topic areas, gathers the key findings of the papers
placed in it (from the excerpt step) and asks a self-hosted LLM to ORGANISE them
into a short, cited digest -- it may only restate and group the findings, never
conclude beyond them. Output feeds the "Evidence" tab (window.SYNTHESES).

Privacy-first: this runs entirely against a self-hosted Ollama. No paper content
and no derived data is ever sent to a third-party API.

Usage (on the pod, with Ollama serving the model):
  python synthesize_findings.py --model qwen2.5:32b
  python synthesize_findings.py --model qwen2.5:32b --host http://localhost:11434
"""

import argparse
import datetime
import json
import os
import re
import sys

try:
    import requests
except ImportError:  # reported by main(); keeps the pure helpers importable for tests
    requests = None

# --- presentation order of the topic areas (kept in sync with build_data.py) ---
CATEGORY_ORDER = [
    "quantum_fundamentals",
    "mathematical_foundations",
    "pqc_primitives",
    "standardized_algorithms",
    "cryptanalysis",
    "protocols_applications",
    "hybrid_cryptography",
    "implementation_performance",
    "migration_agility",
    "research_directions",
]


# ---------------------------------------------------------------- self-hosted LLM
def _parse_json(s):
    s = (s or "").strip()
    i, j = s.find("{"), s.rfind("}")
    if i == -1 or j == -1:
        raise ValueError("no JSON object in model output")
    return json.loads(s[i : j + 1])


class OllamaClient:
    def __init__(self, model, host, timeout=1800):
        self.model, self.host, self.timeout = model, host.rstrip("/"), timeout

    def complete(self, prompt):
        r = requests.post(
            f"{self.host}/api/generate",
            timeout=self.timeout,
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.2},
            },
        )
        r.raise_for_status()
        return _parse_json(r.json().get("response", ""))


# ---------------------------------------------------------------- data prep
def load_inputs(corpus_path, excerpts_path):
    corpus = json.load(open(corpus_path, encoding="utf-8"))
    ex = json.load(open(excerpts_path, encoding="utf-8")).get("excerpts", {})
    findings = {}
    for k, r in ex.items():
        if r.get("status") == "ok" and r.get("excerpt"):
            kf = [
                f
                for f in (r["excerpt"].get("key_findings") or [])
                if isinstance(f, str) and f.strip()
            ]
            if kf:
                findings[k] = kf
    return corpus, findings


def paper_meta(corpus):
    m = {}
    for e in corpus.get("papers", []):
        doi = e.get("doi")
        url = (
            e.get("url")
            or (f"https://doi.org/{doi}" if doi else "")
            or e.get("oa_pdf_url")
            or e.get("pdf_url")
            or ""
        )
        m[e.get("key")] = {"title": e.get("title") or "Untitled", "year": e.get("year"), "url": url}
    return m


def group_by_category(corpus, findings, meta):
    cat_name, order, cat_papers = {}, [], {}
    for t in corpus.get("taxonomy", []):
        cid, cname = t.get("category_id"), t.get("category_name")
        if cid not in cat_name:
            cat_name[cid] = cname
            cat_papers[cid] = {}
            order.append(cid)
    for e in corpus.get("papers", []):
        k = e.get("key")
        if k not in findings:
            continue
        for pl in e.get("placements", []):
            cid = pl.get("category_id")
            if cid in cat_papers:
                cat_papers[cid].setdefault(
                    k, {**meta.get(k, {}), "key": k, "findings": findings[k]}
                )
    ids = [c for c in CATEGORY_ORDER if c in cat_name] + [
        c for c in order if c not in CATEGORY_ORDER
    ]
    return [(cid, cat_name[cid], list(cat_papers[cid].values())) for cid in ids]


# ---------------------------------------------------------------- prompt + assemble
def build_prompt(cname, papers, max_papers=80):
    papers = papers[:max_papers]
    refmap, lines = {}, []
    for i, p in enumerate(papers, 1):
        refmap[i] = p
        yr = f" ({p['year']})" if p.get("year") else ""
        lines.append(f"[{i}] {p.get('title', 'Untitled')}{yr}: " + "; ".join(p["findings"]))
    prompt = (
        f'You are building an evidence digest for the post-quantum cryptography topic area "{cname}".\n'
        f"Below are key findings extracted from {len(papers)} research papers in this area, each numbered.\n\n"
        + "\n".join(lines)
        + "\n\nOrganise these findings into a short digest. Rules:\n"
        "- Group related findings into 3 to 6 points.\n"
        "- Each point restates, in your own words, what the research found, and cites the paper "
        "number(s) it comes from, e.g. [1] or [2,4].\n"
        "- Use ONLY the findings above. Do not add claims, conclusions, recommendations, or outside knowledge.\n"
        "- Keep each point to one or two sentences.\n"
        "- Also give a one-sentence overview of what this body of work covers (no conclusions beyond the findings).\n"
        'Respond with JSON only: {"overview": "...", "points": [{"point": "...", "refs": [1, 3]}]}'
    )
    return prompt, refmap


_TEXT_KEYS = ("point", "text", "finding", "statement", "summary", "description", "content")
_REF_KEYS = ("refs", "ref", "references", "reference", "papers", "sources", "citations", "cites")
_INLINE_REFS = re.compile(r"\[\s*(\d+(?:\s*[,;]\s*\d+)*)\s*\]")


def _ref_numbers(value):
    """Every paper number in *value*: 3, "3", "[1, 4]", [1, "2"], {"id": 5} ..."""
    if isinstance(value, bool) or value is None:
        return []
    if isinstance(value, (int, float)):
        return [int(value)]
    if isinstance(value, str):
        return [int(n) for n in re.findall(r"\d+", value)]
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, (list, tuple)):
        return [n for item in value for n in _ref_numbers(item)]
    return []


def normalise_points(data):
    """Turn whatever the model returned into [(text, [paper numbers])].

    The prompt asks for {"points": [{"point": "...", "refs": [1, 3]}]}. Large
    models follow that; small ones often return the points as plain strings
    with the citation inline ("... [1, 3]"), as an object keyed "1", "2", ...,
    or under another key name. All of those carry the same information, so they
    are read rather than rejected.
    """
    raw = (
        data.get("points") if isinstance(data, dict) else (data if isinstance(data, list) else None)
    )
    if raw is None and isinstance(data, dict):
        raw = next((data[k] for k in ("findings", "digest", "items", "results") if k in data), None)
    if isinstance(raw, dict):
        raw = [raw] if any(k in raw for k in _TEXT_KEYS) else list(raw.values())
    if isinstance(raw, str):
        raw = [raw]
    out = []
    for item in raw if isinstance(raw, (list, tuple)) else []:
        if isinstance(item, str):
            text, refs = item, []
        elif isinstance(item, dict):
            text = next((item[k] for k in _TEXT_KEYS if isinstance(item.get(k), str)), "")
            refs = [n for k in _REF_KEYS if k in item for n in _ref_numbers(item[k])]
        else:
            continue
        text = text.strip()
        if not refs:  # citation written into the sentence itself
            refs = [n for group in _INLINE_REFS.findall(text) for n in _ref_numbers(group)]
        if text:
            out.append((text, list(dict.fromkeys(refs))))
    return out


def assemble(cid, cname, papers, data, refmap):
    pts = []
    for text, refs in normalise_points(data):
        cited = []
        for n in refs:
            p = refmap.get(n)
            if p:
                cited.append(
                    {
                        "title": p.get("title"),
                        "year": p.get("year"),
                        "url": p.get("url"),
                        "key": p.get("key"),
                    }
                )
        pts.append({"point": text, "papers": cited})
    if not pts:
        raise ValueError("the model's answer contained no usable points")
    overview = data.get("overview") if isinstance(data, dict) else ""
    return {
        "id": cid,
        "name": cname,
        "nPapers": len(papers),
        "nFindings": sum(len(p["findings"]) for p in papers),
        "overview": overview.strip() if isinstance(overview, str) else "",
        "points": pts,
        "status": "ok",
    }


# ---------------------------------------------------------------- output
def _atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def write_outputs(out_path, js_path, model, results):
    cats = list(results.values())
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    full = {
        "schema_version": "1.0",
        "model": model,
        "self_hosted": True,
        "generated_at": now,
        "categories": cats,
    }
    _atomic(out_path, json.dumps(full, ensure_ascii=False, indent=2))
    js = {"generated": now[:10], "model": model, "categories": cats}
    os.makedirs(os.path.dirname(js_path) or ".", exist_ok=True)
    _atomic(js_path, "window.SYNTHESES = " + json.dumps(js, ensure_ascii=False) + ";\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="corpus.json")
    ap.add_argument("--excerpts", default="excerpts.json")
    ap.add_argument("--out", default="syntheses.json")
    ap.add_argument("--js", default="docs/syntheses.js")
    ap.add_argument("--model", default="qwen2.5:32b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--min-papers", type=int, default=1, help="skip categories with fewer papers")
    ap.add_argument("--limit", type=int, default=0, help="only first N categories (testing)")
    ap.add_argument(
        "--timeout", type=int, default=1800, help="seconds to wait for one model call (CPU is slow)"
    )
    ap.add_argument(
        "--retries", type=int, default=2, help="extra attempts when an answer is unusable or thin"
    )
    ap.add_argument(
        "--min-points", type=int, default=3, help="fewer points than this counts as a thin digest"
    )
    ap.add_argument(
        "--redo", default="", help="comma-separated area ids or names to rebuild even if finished"
    )
    a = ap.parse_args()
    if requests is None:
        sys.exit("Missing dependency: requests. Run:  pip install requests")

    corpus, findings = load_inputs(a.corpus, a.excerpts)
    groups = group_by_category(corpus, findings, paper_meta(corpus))
    if a.limit:
        groups = groups[: a.limit]

    done = {}
    if os.path.exists(a.out):
        prev = json.load(open(a.out, encoding="utf-8"))
        done = {c["id"]: c for c in prev.get("categories", []) if c.get("status") == "ok"}

    client = OllamaClient(a.model, a.host, a.timeout)
    redo = {x.strip().lower() for x in a.redo.split(",") if x.strip()}
    results, thin = {}, []
    for cid, cname, papers in groups:
        n_findings = sum(len(p["findings"]) for p in papers)
        cached = done.get(cid)
        # Reuse a finished digest only while it still covers the same material;
        # once more papers have summaries it is rebuilt, so it cannot go stale.
        forced = cid.lower() in redo or cname.lower() in redo
        same = cached and (cached.get("nPapers"), cached.get("nFindings")) == (
            len(papers),
            n_findings,
        )
        if same and not forced:
            results[cid] = cached
            print(f"keep {cname} (unchanged, {len(papers)} papers)")
            continue
        if len(papers) < a.min_papers:
            results[cid] = {
                "id": cid,
                "name": cname,
                "nPapers": len(papers),
                "nFindings": 0,
                "overview": "",
                "points": [],
                "status": "skipped_no_papers",
            }
            print(f"skip {cname} ({len(papers)} papers)")
            continue
        prompt, refmap = build_prompt(cname, papers)
        # A good digest has a few points. Small models sometimes return one, or an
        # answer that cannot be read; both are tried again and the fullest answer
        # wins. A timeout or connection error is not retried.
        need = min(a.min_points, n_findings)
        best, problem = None, None
        for attempt in range(a.retries + 1):
            try:
                candidate = assemble(cid, cname, papers, client.complete(prompt), refmap)
            except ValueError as e:
                problem, note = e, f"unusable answer ({e})"
            except Exception as e:
                problem = e
                break
            else:
                if best is None or len(candidate["points"]) > len(best["points"]):
                    best = candidate
                if len(best["points"]) >= need:
                    break
                note = f"only {len(candidate['points'])} point(s)"
            if attempt < a.retries:
                print(f"     {cname}: {note}; trying again")
        if best is not None:
            results[cid] = best
            print(f"ok   {cname}: {len(best['points'])} points from {len(papers)} papers")
            if len(best["points"]) < need:
                thin.append(cid)
        else:
            results[cid] = {
                "id": cid,
                "name": cname,
                "nPapers": len(papers),
                "nFindings": 0,
                "overview": "",
                "points": [],
                "status": "llm_failed",
            }
            print(f"FAIL {cname}: {problem}")
        write_outputs(a.out, a.js, a.model, results)
    write_outputs(a.out, a.js, a.model, results)
    ok = sum(1 for c in results.values() if c.get("status") == "ok")
    print(f"\n{ok}/{len(results)} categories have a digest -> {a.out}, {a.js}")
    if thin:
        print(
            f"thin digests (fewer than {a.min_points} points): run again with --redo {','.join(thin)}"
        )


if __name__ == "__main__":
    main()
