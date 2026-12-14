"""The run file is published as a workflow artifact, so it must carry no abstracts.

scripts/strip_run_abstracts.py runs in the discovery workflow right after the
run file arrives from the pod. These tests check that it removes every
abstract, leaves everything else alone, and that the merge produces the same
corpus from the stripped file as from the original.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_SCRIPT = _ROOT / "scripts" / "strip_run_abstracts.py"
_spec = importlib.util.spec_from_file_location("strip_run_abstracts", _SCRIPT)
sra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sra)

SECRET = "FULL ABSTRACT TEXT that must not be published"


def _run_file() -> dict:
    paper = {
        "title": "A paper",
        "abstract": SECRET,
        "authors": ["A. Author"],
        "year": 2025,
        "doi": "10.1/x",
        "url": "https://example.org/p",
        "source": "openalex",
        "content_hash": "a" * 64,
        "citation_count": 3,
    }
    return {
        "run_id": "r1",
        "started_at": "2026-12-06T00:00:00Z",
        "finished_at": "2026-12-06T01:00:00Z",
        "taxonomy_version": "1.0",
        "llm_model": "test-model",
        "results": [
            {
                "category_id": "cryptanalysis",
                "category_name": "Cryptanalysis",
                "subcategory_name": "Lattice attacks",
                "generated_at": "2026-12-06T01:00:00Z",
                "selected_papers": [
                    {
                        "paper": paper,
                        "composite_score": 7.0,
                        "llm": {"relevance": 8, "rationale": "relevant"},
                    }
                ],
                # not in today's schema - the script must still catch it
                "debug": {"shortlist": [{"title": "Other", "abstract": SECRET}]},
            }
        ],
    }


def test_removes_abstracts_at_any_depth_and_nothing_else():
    run = _run_file()
    before = json.loads(json.dumps(run))
    assert sra.strip_abstracts(run) == 2
    assert SECRET not in json.dumps(run)
    paper = run["results"][0]["selected_papers"][0]["paper"]
    expected = dict(before["results"][0]["selected_papers"][0]["paper"])
    del expected["abstract"]
    assert paper == expected
    assert sra.strip_abstracts(run) == 0  # idempotent


def test_cli_rewrites_the_file_in_place(tmp_path):
    path = tmp_path / "latest.json"
    path.write_text(json.dumps(_run_file()), encoding="utf-8")
    done = subprocess.run(
        [sys.executable, str(_SCRIPT), str(path)], capture_output=True, text=True, check=True
    )
    assert "removed 2 abstract(s)" in done.stdout
    assert SECRET not in path.read_text(encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8"))["run_id"] == "r1"
    assert [p.name for p in tmp_path.iterdir()] == ["latest.json"]  # no temp file left behind


def test_cli_fails_and_leaves_no_partial_file_on_bad_input(tmp_path):
    path = tmp_path / "latest.json"
    path.write_text('{"results": [truncated', encoding="utf-8")
    done = subprocess.run([sys.executable, str(_SCRIPT), str(path)], capture_output=True, text=True)
    assert done.returncode != 0
    assert [p.name for p in tmp_path.iterdir()] == ["latest.json"]


def test_merge_gives_the_same_corpus_with_or_without_abstracts(tmp_path):
    def merged(run: dict, name: str) -> list:
        run_path, corpus_path = tmp_path / f"{name}.json", tmp_path / f"{name}-corpus.json"
        run_path.write_text(json.dumps(run), encoding="utf-8")
        subprocess.run(
            [sys.executable, str(_ROOT / "merge_corpus.py"), "--run", str(run_path)]
            + ["--corpus", str(corpus_path)],
            check=True,
            capture_output=True,
        )
        return json.loads(corpus_path.read_text(encoding="utf-8"))["papers"]

    stripped = _run_file()
    sra.strip_abstracts(stripped)
    assert merged(stripped, "stripped") == merged(_run_file(), "full")


def test_discovery_workflow_strips_before_merge_and_upload():
    """The order in the workflow is what keeps abstracts out of the artifact."""
    text = (_ROOT / ".github" / "workflows" / "discovery.yml").read_text(encoding="utf-8")
    strip = text.index("scripts/strip_run_abstracts.py data/output/latest.json")
    assert text.index("Fetch run back from the pod") < strip
    assert strip < text.index("python merge_corpus.py --run data/output/latest.json")
    assert strip < text.index("Upload run artifact")
    assert "rm -f data/output/latest.json; exit 1" in text  # fail closed
