#!/usr/bin/env python3
"""
init_corpus.py - create an EMPTY corpus.json that already knows the taxonomy.

A new deployment has no papers yet, but the site needs the full category /
subcategory structure to render (the Explorer, Coverage and Mind Map views all
show the taxonomy, including 0-paper subcategories). Normally merge_corpus.py
captures that structure from a discovery run; this script captures it straight
from config/taxonomy.yaml so the site works before the first run lands.

It also (re)creates the empty companions excerpts.json / syntheses.json and
docs/syntheses.js, so every view has a well-formed file to load.

Safety: refuses to touch a corpus that already holds papers. It may be re-run
on an empty corpus (for example after editing the taxonomy before the first
discovery run), and it never deletes anything.

Usage:
  python scripts/init_corpus.py                    # writes ./corpus.json etc.
  python scripts/init_corpus.py --taxonomy config/taxonomy.yaml --corpus corpus.json
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

import yaml

CORPUS_SCHEMA = "1.0"


def _atomic_write(path: str, text: str) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _write_if_absent(path: str, text: str) -> bool:
    if os.path.exists(path):
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    _atomic_write(path, text)
    return True


def taxonomy_block(taxonomy: dict) -> list[dict]:
    """The corpus's embedded taxonomy: same shape merge_corpus.py produces."""
    return [
        {
            "category_id": cat["id"],
            "category_name": cat["name"],
            "subcategories": [sub["name"] for sub in cat["subcategories"]],
        }
        for cat in taxonomy["categories"]
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--taxonomy", default="config/taxonomy.yaml")
    ap.add_argument("--corpus", default="corpus.json")
    ap.add_argument("--excerpts", default="excerpts.json")
    ap.add_argument("--syntheses", default="syntheses.json")
    ap.add_argument("--syntheses-js", default="docs/syntheses.js")
    a = ap.parse_args()

    with open(a.taxonomy, encoding="utf-8") as f:
        taxonomy = yaml.safe_load(f)

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    corpus = {
        "schema_version": CORPUS_SCHEMA,
        "taxonomy_version": str(taxonomy.get("version", "")),
        "corpus_updated_at": now,
        "runs": [],
        "taxonomy": taxonomy_block(taxonomy),
        "papers": [],
    }

    if os.path.exists(a.corpus):
        with open(a.corpus, encoding="utf-8") as f:
            existing = json.load(f)
        if existing.get("papers"):
            print(
                f"{a.corpus} already holds {len(existing['papers'])} papers - refusing to "
                "re-initialise it. Merge discovery runs with merge_corpus.py instead.",
                file=sys.stderr,
            )
            return 1
        # Re-initialising an empty corpus: keep its history fields.
        corpus["runs"] = existing.get("runs", [])
        for key in ("refreshes", "last_refreshed_at"):
            if key in existing:
                corpus[key] = existing[key]

    _atomic_write(a.corpus, json.dumps(corpus, ensure_ascii=False, indent=2) + "\n")
    n_subs = sum(len(c["subcategories"]) for c in corpus["taxonomy"])
    print(
        f"Wrote {a.corpus}: {len(corpus['taxonomy'])} categories, {n_subs} subcategories, 0 papers"
    )

    empty_excerpts = {
        "schema_version": "1.0",
        "model": None,
        "generated_at": None,
        "excerpts": {},
    }
    empty_syntheses = {
        "schema_version": "1.0",
        "model": None,
        "self_hosted": True,
        "generated_at": None,
        "categories": [],
    }
    created = [
        (a.excerpts, json.dumps(empty_excerpts, indent=2) + "\n"),
        (a.syntheses, json.dumps(empty_syntheses, indent=2) + "\n"),
        (
            a.syntheses_js,
            "window.SYNTHESES = "
            + json.dumps({"generated": "", "model": "", "categories": []})
            + ";\n",
        ),
    ]
    for path, text in created:
        if _write_if_absent(path, text):
            print(f"Wrote {path} (empty)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
