"""End-to-end data path: pipeline run -> merge_corpus.py -> build_data.py.

The discovery workflow chains three programs: the retrieval pipeline writes
`latest.json`, `merge_corpus.py` folds it into the durable `corpus.json`, and
`build_data.py` turns the corpus into the `docs/pqc_data.js` the site loads.
Each has unit coverage of its own; this test runs the chain as the workflow
does (the two scripts as subprocesses) so a field renamed in one stage and not
the next fails here rather than on a scheduled run.

It also covers the empty start: `scripts/init_corpus.py` must produce a corpus
that `build_data.py` accepts before any discovery run exists.

Sources, judge and expander are fakes - no network, no LLM.
"""

from __future__ import annotations

import json
import subprocess
import sys
import zlib
from datetime import datetime, timezone
from pathlib import Path

import pytest

from pqc_retrieval.config import OutputConfig, load_config, load_taxonomy
from pqc_retrieval.models import LLMJudgement, Paper, Subcategory, Taxonomy
from pqc_retrieval.pipeline import runner
from pqc_retrieval.sources.base import PaperSource
from pqc_retrieval.storage.writer import write_run

REPO = Path(__file__).resolve().parent.parent

# Long, mutually distinct titles: the pipeline's fuzzy title dedup (correctly)
# merges near-identical titles, and these fixtures are meant to be four papers.
_VARIANTS = [
    "Measured leakage on embedded targets across three device families",
    "A survey of the last decade of published constructions",
    "Lower bounds and impossibility results in the standard model",
    "Deployment experience from a large production rollout",
]


class _TopicSource(PaperSource):
    """Returns four distinct fake papers per subcategory, tagged with its name."""

    name = "openalex"

    def __init__(self) -> None:
        self.timeout_seconds = 5

    async def fetch(self, subcategory: Subcategory) -> list[Paper]:
        return [
            Paper(
                title=variant,
                abstract=f"Fixture abstract about {subcategory.name}. " * 12,
                authors=["Fixture Author", "Second Author", "Third Author", "Fourth Author"],
                year=2025,
                publication_date="2025-06-01",
                venue="Fixture Venue",
                citation_count=10 * (i + 1),
                doi=f"10.5555/fixture.{zlib.crc32(subcategory.name.encode())}.{i}",
                url=f"https://example.org/{i}",
                pdf_url=f"https://example.org/{i}.pdf",
                source="openalex",
                fetched_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
                content_hash=f"{i:064x}",
            )
            for i, variant in enumerate(_VARIANTS)
        ]


class _FixedJudge:
    def __init__(self, *args, **kwargs) -> None:
        pass

    async def score(self, paper: Paper, subcategory: Subcategory) -> LLMJudgement:
        return LLMJudgement(relevance=8.0, rationale=f"Fixture: matches {subcategory.name}.")


class _NoExpander:
    def __init__(self, *args, **kwargs) -> None:
        pass

    async def expand(self, subcategory: Subcategory) -> list[str]:
        return [subcategory.name, *subcategory.keywords]


def _run(script: str, *args: str, cwd: Path) -> str:
    proc = subprocess.run(  # noqa: S603 - fixed interpreter and repo scripts
        [sys.executable, str(REPO / script), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, f"{script} failed:\n{proc.stdout}\n{proc.stderr}"
    return proc.stdout


def _load_site_data(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    prefix = "window.PQC = "
    assert text.startswith(prefix) and text.rstrip().endswith(";")
    return json.loads(text[len(prefix) :].rstrip().rstrip(";"))


@pytest.mark.asyncio
async def test_run_merge_build_chain(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    full = load_taxonomy(REPO / "config" / "taxonomy.yaml")
    # Two categories, two subcategories each: enough to exercise ordering and counts.
    taxonomy = Taxonomy(
        version=full.version,
        categories=[
            cat.model_copy(update={"subcategories": cat.subcategories[:2]})
            for cat in full.categories[:2]
        ],
    )
    config = load_config(REPO / "config" / "ci.yaml")
    config.runtime.cache_directory = str(tmp_path / "cache")
    config.runtime.audit_log_path = str(tmp_path / "cache" / "audit.jsonl")
    config.llm_screen.enabled = False

    monkeypatch.setattr(runner, "_build_sources", lambda _config: [_TopicSource()])
    monkeypatch.setattr(runner, "LLMJudge", _FixedJudge)
    monkeypatch.setattr(runner, "QueryExpander", _NoExpander)
    monkeypatch.delenv("UNPAYWALL_EMAIL", raising=False)

    run = await runner.run_full(taxonomy, config)
    write_run(run, OutputConfig(directory=str(tmp_path / "out")))
    latest = tmp_path / "out" / "latest.json"
    assert latest.exists()

    corpus_path = tmp_path / "corpus.json"
    _run(
        "merge_corpus.py",
        "--run", str(latest),
        "--corpus", str(corpus_path),
        "--snapshot-dir", str(tmp_path / "snapshots"),
        cwd=tmp_path,
    )  # fmt: skip
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))

    targets = [
        s.target_papers or taxonomy.default_target_papers for _, s in taxonomy.all_subcategories()
    ]
    expected_placements = sum(min(t, len(_VARIANTS)) for t in targets)
    assert sum(len(p["placements"]) for p in corpus["papers"]) == expected_placements
    assert [t["category_id"] for t in corpus["taxonomy"]] == [c.id for c in taxonomy.categories]
    assert all("abstract" not in p for p in corpus["papers"]), "corpus must stay abstract-free"
    snapshot = next((tmp_path / "snapshots").rglob("run-*.json"))
    assert "abstract" not in snapshot.read_text(encoding="utf-8")

    # Merging the same run again must be a no-op (idempotent per run_id).
    before = corpus_path.read_text(encoding="utf-8")
    out = _run("merge_corpus.py", "--run", str(latest), "--corpus", str(corpus_path), cwd=tmp_path)
    assert "already merged" in out
    assert corpus_path.read_text(encoding="utf-8") == before

    site_js = tmp_path / "pqc_data.js"
    _run(
        "build_data.py",
        "-i", str(corpus_path),
        "-o", str(site_js),
        "-e", str(tmp_path / "no-excerpts.json"),
        cwd=tmp_path,
    )  # fmt: skip
    data = _load_site_data(site_js)

    assert [c["id"] for c in data["categories"]] == [c.id for c in taxonomy.categories]
    assert data["totalPapers"] == expected_placements
    assert data["runCount"] == 1
    assert data["model"] == config.llm.model
    for cat, site_cat in zip(taxonomy.categories, data["categories"], strict=True):
        assert [s["name"] for s in site_cat["subs"]] == [s.name for s in cat.subcategories]
        assert site_cat["papers"] == sum(len(s["papers"]) for s in site_cat["subs"])
    paper = data["categories"][0]["subs"][0]["papers"][0]
    # The exact fields the views read.
    for field in ("title", "authors", "nAuthors", "year", "published", "venue", "citations",
                  "score", "relevance", "rationale", "source", "url", "pdf", "excerpt"):  # fmt: skip
        assert field in paper, f"site paper record lost {field!r}"
    assert paper["authors"] == ["Fixture Author", "Second Author", "Third Author"]  # capped at 3
    assert paper["nAuthors"] == 4
    assert paper["published"] == "1 June 2025"
    assert paper["relevance"] == 8.0
    assert paper["abstract"] == ""


def test_init_corpus_then_build_gives_a_complete_empty_site(tmp_path: Path):
    """Before the first discovery run the site must still get the full taxonomy."""
    (tmp_path / "docs").mkdir()
    _run(
        "scripts/init_corpus.py",
        "--taxonomy", str(REPO / "config" / "taxonomy.yaml"),
        "--corpus", str(tmp_path / "corpus.json"),
        "--excerpts", str(tmp_path / "excerpts.json"),
        "--syntheses", str(tmp_path / "syntheses.json"),
        "--syntheses-js", str(tmp_path / "docs" / "syntheses.js"),
        cwd=tmp_path,
    )  # fmt: skip
    _run(
        "build_data.py",
        "-i", str(tmp_path / "corpus.json"),
        "-o", str(tmp_path / "docs" / "pqc_data.js"),
        "-e", str(tmp_path / "excerpts.json"),
        cwd=tmp_path,
    )  # fmt: skip
    data = _load_site_data(tmp_path / "docs" / "pqc_data.js")
    taxonomy = load_taxonomy(REPO / "config" / "taxonomy.yaml")

    assert data["totalPapers"] == 0 and data["uniquePapers"] == 0
    assert [c["id"] for c in data["categories"]] == [c.id for c in taxonomy.categories]
    assert sum(len(c["subs"]) for c in data["categories"]) == len(taxonomy.all_subcategories())
    assert (tmp_path / "docs" / "syntheses.js").read_text().startswith("window.SYNTHESES = ")


def test_init_corpus_refuses_to_overwrite_a_populated_corpus(tmp_path: Path):
    corpus_path = tmp_path / "corpus.json"
    corpus_path.write_text(json.dumps({"papers": [{"key": "doi:10.1/x"}], "runs": []}))
    proc = subprocess.run(  # noqa: S603
        [sys.executable, str(REPO / "scripts" / "init_corpus.py"),
         "--taxonomy", str(REPO / "config" / "taxonomy.yaml"), "--corpus", str(corpus_path)],
        cwd=tmp_path, capture_output=True, text=True, timeout=60,
    )  # fmt: skip
    assert proc.returncode == 1
    assert "refusing" in proc.stderr
    assert json.loads(corpus_path.read_text())["papers"] == [{"key": "doi:10.1/x"}]


def test_committed_site_data_matches_the_committed_corpus(tmp_path: Path):
    """docs/pqc_data.js is generated; a stale copy means someone forgot `make build-site`."""
    out = tmp_path / "pqc_data.js"
    _run(
        "build_data.py",
        "-i", str(REPO / "corpus.json"),
        "-o", str(out),
        "-e", str(REPO / "excerpts.json"),
        cwd=tmp_path,
    )  # fmt: skip
    assert _load_site_data(out) == _load_site_data(REPO / "docs" / "pqc_data.js")
