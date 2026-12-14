"""One paper must stay one corpus entry, however a later run reaches it.

Covers merge_corpus.py's identity rules: version-less arXiv ids, the ePrint
report number as a stable key, and recognising a stored paper under a second
identifier. Runs merge_corpus.py as a subprocess, the way the workflows do.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("merge_corpus", _ROOT / "merge_corpus.py")
mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mc)


def _paper(**over):
    p = {
        "title": "A paper",
        "authors": ["A. Author"],
        "year": 2025,
        "publication_date": "2025-03-04",
        "venue": "",
        "citation_count": None,
        "doi": None,
        "arxiv_id": None,
        "semantic_scholar_id": None,
        "url": "https://example.org/p",
        "pdf_url": None,
        "oa_pdf_url": None,
        "source": "openalex",
        "content_hash": "a" * 64,
        "abstract": "Abstract text that must never reach the corpus.",
    }
    p.update(over)
    return p


def _run(run_id: str, day: str, papers: list[dict], sub: str = "ML-KEM (FIPS 203)") -> dict:
    return {
        "run_id": run_id,
        "started_at": f"{day}T00:00:00Z",
        "finished_at": f"{day}T01:00:00Z",
        "taxonomy_version": "1.0",
        "llm_model": "test-model",
        "results": [
            {
                "category_id": "standardized_algorithms",
                "category_name": "Standardized Algorithms",
                "subcategory_name": sub,
                "generated_at": f"{day}T01:00:00Z",
                "selected_papers": [
                    {
                        "paper": p,
                        "composite_score": 7.0,
                        "llm": {"relevance": 8, "rationale": "relevant"},
                    }
                    for p in papers
                ],
            }
        ],
    }


def _merge(tmp_path: Path, *runs: dict) -> dict:
    corpus = tmp_path / "corpus.json"
    for i, run in enumerate(runs):
        run_file = tmp_path / f"run{i}.json"
        run_file.write_text(json.dumps(run), encoding="utf-8")
        subprocess.run(
            [sys.executable, str(_ROOT / "merge_corpus.py"), "--run", str(run_file)]
            + ["--corpus", str(corpus)],
            check=True,
            capture_output=True,
            text=True,
        )
    return json.loads(corpus.read_text(encoding="utf-8"))


# ---------- key derivation ----------
def test_arxiv_key_ignores_the_version_suffix():
    assert mc.paper_key(_paper(arxiv_id="2310.12345v1")) == "arxiv_id:2310.12345"
    assert mc.paper_key(_paper(arxiv_id="2310.12345v12")) == "arxiv_id:2310.12345"
    assert mc.paper_key(_paper(arxiv_id="2310.12345")) == "arxiv_id:2310.12345"


def test_doi_still_wins_and_is_lowercased():
    p = _paper(doi="10.1007/ABC-1", arxiv_id="2310.12345v2", semantic_scholar_id="S2")
    assert mc.paper_key(p) == "doi:10.1007/abc-1"


def test_eprint_report_number_is_the_key_not_the_content_hash():
    p = _paper(
        url="https://eprint.iacr.org/2024/1234", pdf_url="https://eprint.iacr.org/2024/1234.pdf"
    )
    assert mc.paper_key(p) == "eprint:2024/1234"
    # only a genuine ePrint address counts
    assert mc.eprint_id({"url": "https://evil.example/eprint.iacr.org/2024/1234"}) is None
    assert mc.eprint_id({"url": "https://eprint.iacr.org/2024/1234/extra"}) is None


def test_content_hash_remains_the_last_resort():
    assert mc.paper_key(_paper()) == "content_hash:" + "a" * 64


def test_arxiv_doi_and_arxiv_id_are_the_same_identity():
    by_doi = mc.identity_keys(_paper(doi="10.48550/arXiv.2310.12345"))
    by_id = mc.identity_keys(_paper(arxiv_id="2310.12345v3"))
    assert set(by_doi) & set(by_id) >= {"arxiv_id:2310.12345", "doi:10.48550/arxiv.2310.12345"}


# ---------- merge behaviour ----------
def test_revised_eprint_paper_is_not_added_twice(tmp_path):
    """A revision changes the abstract, and so the content hash - not the paper."""
    url = "https://eprint.iacr.org/2025/0042"
    v1 = _paper(url=url, source="iacr_eprint", content_hash="1" * 64)
    v2 = _paper(url=url, source="iacr_eprint", content_hash="2" * 64, title="A paper (revised)")
    corpus = _merge(tmp_path, _run("r1", "2026-12-06", [v1]), _run("r2", "2026-12-13", [v2]))
    assert [e["key"] for e in corpus["papers"]] == ["eprint:2025/0042"]
    assert corpus["papers"][0]["first_seen"] == "2026-12-06"
    assert corpus["papers"][0]["last_seen"] == "2026-12-13"


def test_new_arxiv_version_is_not_added_twice(tmp_path):
    v1 = _paper(arxiv_id="2310.12345v1", source="arxiv")
    v2 = _paper(arxiv_id="2310.12345v2", source="arxiv", content_hash="b" * 64)
    corpus = _merge(tmp_path, _run("r1", "2026-12-06", [v1]), _run("r2", "2026-12-13", [v2]))
    assert len(corpus["papers"]) == 1


def test_preprint_found_again_by_doi_keeps_its_key_and_learns_the_doi(tmp_path):
    """excerpts.json is keyed on the corpus key, so the key must not move."""
    first = _paper(arxiv_id="2310.12345v1", source="arxiv")
    later = _paper(
        arxiv_id="2310.12345", doi="10.1007/978-3-031-1", source="openalex", citation_count=14
    )
    again = _paper(doi="10.1007/978-3-031-1", source="openalex", citation_count=15)
    corpus = _merge(
        tmp_path,
        _run("r1", "2026-12-06", [first]),
        _run("r2", "2026-12-13", [later]),
        _run("r3", "2026-12-20", [again]),  # reachable through the learned DOI alone
    )
    assert len(corpus["papers"]) == 1
    entry = corpus["papers"][0]
    assert entry["key"] == "arxiv_id:2310.12345"
    assert entry["doi"] == "10.1007/978-3-031-1"
    assert entry["citation_count"] == 15


def test_source_without_citation_data_does_not_zero_a_known_count(tmp_path):
    with_count = _paper(doi="10.1/x", citation_count=37)
    from_eprint = _paper(doi="10.1/x", citation_count=None, source="iacr_eprint")
    corpus = _merge(
        tmp_path, _run("r1", "2026-12-06", [with_count]), _run("r2", "2026-12-13", [from_eprint])
    )
    assert corpus["papers"][0]["citation_count"] == 37


def test_two_spellings_of_one_paper_in_a_single_run_merge(tmp_path):
    a = _paper(arxiv_id="2310.12345v1", source="arxiv")
    b = _paper(arxiv_id="2310.12345", source="semantic_scholar", semantic_scholar_id="abc")
    run = _run("r1", "2026-12-06", [a])
    second = _run("r1", "2026-12-06", [b], sub="ML-DSA (FIPS 204)")["results"][0]
    run["results"].append(second)
    corpus = _merge(tmp_path, run)
    assert len(corpus["papers"]) == 1
    assert len(corpus["papers"][0]["placements"]) == 2
    assert corpus["runs"][0]["papers_selected"] == 1


def test_distinct_papers_stay_distinct_and_abstracts_never_land(tmp_path):
    a = _paper(url="https://eprint.iacr.org/2025/0001", source="iacr_eprint")
    b = _paper(url="https://eprint.iacr.org/2025/0002", source="iacr_eprint", title="Another")
    corpus = _merge(tmp_path, _run("r1", "2026-12-06", [a, b]))
    assert sorted(e["key"] for e in corpus["papers"]) == ["eprint:2025/0001", "eprint:2025/0002"]
    assert all("abstract" not in e for e in corpus["papers"])
