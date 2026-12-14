#!/usr/bin/env python3
"""Remove every abstract from a pipeline run file, in place.

The discovery workflow fetches `latest.json` from the GPU pod with full
abstracts (the judge needs them). Nothing after that point does: the corpus is
abstract-free by design, and merge_corpus.py reads only bibliographic fields.
The workflow also uploads the run file as an Actions artifact, which on a
public repository any signed-in GitHub user can download - so the abstracts
are dropped as soon as the file arrives, before it is merged or uploaded.

Every key named "abstract" is removed at any depth, so a change to the run
schema cannot quietly bring abstracts back. The write is atomic.

Standard library only (the workflow has no `pip install` step at this point).

Usage: python scripts/strip_run_abstracts.py data/output/latest.json
"""

from __future__ import annotations

import json
import os
import sys
import tempfile


def strip_abstracts(node) -> int:
    """Delete every "abstract" key under *node* in place; return how many."""
    removed = 0
    if isinstance(node, dict):
        if "abstract" in node:
            del node["abstract"]
            removed += 1
        for value in node.values():
            removed += strip_abstracts(value)
    elif isinstance(node, list):
        for item in node:
            removed += strip_abstracts(item)
    return removed


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    path = argv[1]
    with open(path, encoding="utf-8") as f:
        run = json.load(f)
    removed = strip_abstracts(run)

    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".strip-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(run, f, ensure_ascii=False)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print(f"removed {removed} abstract(s) from {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
