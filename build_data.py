#!/usr/bin/env python3
"""Adapter: corpus.json -> pqc_data.js (window.PQC) for the Home / Explorer /
Coverage / Evidence / Landscape / Mind Map / 3D Graph views.

Reads the durable, paper-centric corpus (model A) and inverts it into the
category -> subcategory -> papers tree the views render. Uses the corpus's
embedded `taxonomy` for full structure + order (incl. 0-paper subcategories),
and attaches selected papers from `papers`. Carries first_seen/last_seen
through so the views can flag what's new. No abstract (corpus is abstract-free).

Standard library only: the weekly refresh workflow runs this with no
`pip install` step.

Usage: python build_data.py -i corpus.json -o docs/pqc_data.js
"""

import argparse
import datetime
import json
import os
from collections import defaultdict

# Canonical presentation order of the ten topic areas (taxonomy v1.0). Ids not
# listed here (a category added to config/taxonomy.yaml later) are appended in
# the order the corpus's taxonomy block lists them.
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


def pub_display(iso):
    """Publication date for display, degrading gracefully:
    '2024-11-20' -> '20 November 2024', '2024-11' -> 'November 2024',
    '2024' -> '2024'. Empty string when unknown. Cross-platform (no %-d)."""
    s = (iso or "").strip()
    if not s:
        return ""
    try:
        d = datetime.date.fromisoformat(s[:10])
        return f"{d.day} {d.strftime('%B')} {d.year}"
    except ValueError:
        pass
    try:
        return datetime.datetime.strptime(s[:7], "%Y-%m").strftime("%B %Y")
    except ValueError:
        pass
    return s[:4] if s[:4].isdigit() else ""  # unparseable: show nothing, never the raw value


# ---- type guards -----------------------------------------------------------
# corpus.json is assembled from third-party API responses and from a run file
# produced on a rented machine. The pages call number methods on some fields
# (score.toFixed, citations.toLocaleString) and build links from others, so each
# value is forced to the type the pages expect before it is published. A field
# of the wrong type is dropped to its neutral value rather than passed through.
def _text(v, limit=2000):
    return v.strip()[:limit] if isinstance(v, str) else ""


def _number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return v if v == v and abs(v) != float("inf") else None  # reject NaN / infinity


def _count(v):
    n = _number(v)
    return int(n) if n is not None and n >= 0 else 0


def _year(v):
    n = _number(v)
    return int(n) if n is not None and 1000 <= n <= 9999 else None


def _http_url(v):
    u = _text(v)
    return u if u.lower().startswith(("https://", "http://")) else ""


def paper_for(entry, pl, excerpts):
    raw_authors = entry.get("authors")
    authors = (
        [a.strip()[:200] for a in raw_authors if isinstance(a, str) and a.strip()]
        if isinstance(raw_authors, list)
        else []
    )
    doi = _text(entry.get("doi"), 200)
    oa_pdf = _http_url(entry.get("oa_pdf_url"))
    pdf = _http_url(entry.get("pdf_url"))
    landing = (
        _http_url(entry.get("url")) or (f"https://doi.org/{doi}" if doi else "") or oa_pdf or pdf
    )
    return {
        "title": _text(entry.get("title"), 500) or "Untitled",
        "authors": authors[:3],
        "nAuthors": len(authors),
        "year": _year(entry.get("year")),
        "published": pub_display(_text(entry.get("publication_date"), 40)),  # "20 November 2024"
        "venue": _text(entry.get("venue"), 300),
        "citations": _count(entry.get("citation_count")),
        "score": _number(pl.get("composite_score")),
        "relevance": _number(pl.get("llm_relevance")),
        "rationale": _text(pl.get("rationale")),
        "abstract": "",  # corpus is abstract-free by design
        "source": _text(entry.get("source"), 40),
        "url": landing,  # landing page - opens in the browser
        "pdf": oa_pdf or pdf,  # full-text PDF (may download)
        "excerpt": excerpts.get(
            entry.get("key")
        ),  # {summary, key_findings, topic_relevance, ...} or None
        "first_seen": entry.get("first_seen"),
        "last_seen": entry.get("last_seen"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--input", required=True, help="corpus.json")
    ap.add_argument("-o", "--output", required=True, help="docs/pqc_data.js")
    ap.add_argument(
        "-e",
        "--excerpts",
        default="excerpts.json",
        help="excerpts.json - folded in if present (optional)",
    )
    a = ap.parse_args()
    corpus = json.load(open(a.input, encoding="utf-8"))
    papers = corpus.get("papers", [])
    taxonomy = corpus.get("taxonomy", [])
    if not taxonomy:
        raise SystemExit(
            "corpus has no `taxonomy` block - create one with scripts/init_corpus.py "
            "(empty corpus) or merge a discovery run with merge_corpus.py"
        )

    # load excerpts (corpus key -> excerpt object) for papers with an `ok` summary
    excerpts = {}
    if os.path.exists(a.excerpts):
        ex = json.load(open(a.excerpts, encoding="utf-8"))
        for k, r in ex.get("excerpts", {}).items():
            if r.get("status") == "ok" and r.get("excerpt"):
                excerpts[k] = r["excerpt"]

    # (category_id, subcategory_name) -> [paper objects]
    bucket = defaultdict(list)
    for entry in papers:
        for pl in entry.get("placements", []):
            bucket[(pl.get("category_id"), pl.get("subcategory_name"))].append(
                paper_for(entry, pl, excerpts)
            )

    # build categories from the taxonomy, preserving subcategory order
    cat_name, cat_subs, first_order = {}, {}, []
    for t in taxonomy:
        cid, cname = t.get("category_id"), t.get("category_name")
        for sub in t.get("subcategories", []):
            if cid not in cat_subs:
                cat_subs[cid] = []
                cat_name[cid] = cname
                first_order.append(cid)
            cat_subs[cid].append((sub, bucket.get((cid, sub), [])))

    # emit categories in canonical order (unknown ids appended after)
    ids = [c for c in CATEGORY_ORDER if c in cat_subs] + [
        c for c in first_order if c not in CATEGORY_ORDER
    ]
    categories = []
    for cid in ids:
        subs = cat_subs[cid]
        categories.append(
            {
                "id": cid,
                "name": cat_name[cid],
                "papers": sum(len(ps) for _, ps in subs),
                "subs": [{"name": n, "papers": ps} for (n, ps) in subs],
            }
        )

    total = sum(c["papers"] for c in categories)
    runs = corpus.get("runs", [])
    last = runs[-1] if runs else {}

    def fmt(iso):
        try:
            return datetime.datetime.fromisoformat((iso or "").replace("Z", "+00:00")).strftime(
                "%d %B %Y"
            )
        except Exception:
            return iso or ""

    data = {
        "generated": fmt(last.get("finished_at") or corpus.get("corpus_updated_at")),
        "model": last.get("llm_model") or "",
        "taxonomy_version": corpus.get("taxonomy_version", ""),
        "totalPapers": total,  # placements (matches per-category sums)
        "uniquePapers": len(papers),  # distinct papers in the corpus
        "excerptCount": len(excerpts),  # papers with an AI summary
        "latestRun": (last.get("finished_at") or corpus.get("corpus_updated_at") or "")[:10],
        "runCount": len(runs),
        "categories": categories,
    }
    with open(a.output, "w", encoding="utf-8") as f:
        f.write("window.PQC = " + json.dumps(data, ensure_ascii=False) + ";\n")
    total_subs = sum(len(c["subs"]) for c in categories)
    covered = sum(1 for c in categories for s in c["subs"] if s["papers"])
    print(f"Wrote {a.output}")
    print(
        f"  {len(categories)} categories | {total_subs} subcategories ({covered} covered, {total_subs - covered} empty)"
    )
    print(f"  {total} placements across {len(papers)} unique papers")
    print(f"  {len(excerpts)} papers have a summary folded in")


if __name__ == "__main__":
    main()
