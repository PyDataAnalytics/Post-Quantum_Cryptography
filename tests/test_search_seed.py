"""The taxonomy's `search_name` must be what reaches the sources.

PQC topic names are often too generic to search on verbatim ("Secure
messaging", "Key and signature sizes"). The taxonomy can give such a topic a
domain-anchored `search_name`; these tests pin the contract that the sources'
query builders use it, that the runner keeps it through query expansion, and
that the shipped taxonomy and configs load.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from pqc_retrieval.config import SourceConfig, load_config, load_taxonomy
from pqc_retrieval.models import Category, Paper, Subcategory
from pqc_retrieval.pipeline.runner import run_subcategory
from pqc_retrieval.sources.arxiv import ArxivSource
from pqc_retrieval.sources.base import PaperSource
from pqc_retrieval.sources.openalex import OpenAlexSource

REPO = Path(__file__).resolve().parent.parent

GENERIC = Subcategory(
    name="Secure messaging",
    search_name="post-quantum secure messaging",
    keywords=["PQXDH", "post-quantum double ratchet"],
)


def test_default_query_uses_search_name_not_display_name():
    source = OpenAlexSource(SourceConfig(), timeout_seconds=5)
    query = source.build_query(GENERIC)
    assert query == '"post-quantum secure messaging" OR PQXDH OR "post-quantum double ratchet"'
    assert '"Secure messaging"' not in query


def test_default_query_falls_back_to_name():
    source = OpenAlexSource(SourceConfig(), timeout_seconds=5)
    sub = Subcategory(name="Hybrid key exchange", keywords=["hybrid KEM"])
    assert source.build_query(sub) == '"Hybrid key exchange" OR "hybrid KEM"'


def test_arxiv_query_uses_search_name_and_category_filter():
    source = ArxivSource(
        SourceConfig(arxiv_categories=["cs.CR", "quant-ph"]),
        timeout_seconds=5,
    )
    query = source._build_arxiv_query(GENERIC)
    assert 'ti:"post-quantum secure messaging"' in query
    assert 'abs:"PQXDH"' in query
    assert 'ti:"Secure messaging"' not in query
    assert query.endswith("AND (cat:cs.CR OR cat:quant-ph)")


class _RecordingSource(PaperSource):
    """Captures the Subcategory the runner hands to sources."""

    name = "openalex"

    def __init__(self) -> None:
        self.seen: list[Subcategory] = []
        self.timeout_seconds = 5

    async def fetch(self, subcategory: Subcategory) -> list[Paper]:
        self.seen.append(subcategory)
        return []


class _FakeExpander:
    """Mimics QueryExpander.expand(): name + keywords + generated queries."""

    async def expand(self, subcategory: Subcategory) -> list[str]:
        return [subcategory.name, *subcategory.keywords, "post-quantum Signal protocol"]


class _NullJudge:
    async def score(self, paper: Paper, subcategory: Subcategory) -> None:
        return None


@pytest.mark.asyncio
async def test_runner_keeps_search_name_through_query_expansion():
    config = load_config(REPO / "config" / "ci.yaml")
    category = Category(id="protocols_applications", name="Protocols", subcategories=[GENERIC])
    source = _RecordingSource()

    await run_subcategory(
        category, GENERIC, [source], _NullJudge(), config, expander=_FakeExpander()
    )

    (fetched,) = source.seen
    assert fetched.search_name == "post-quantum secure messaging"
    terms = fetched.search_terms()
    assert terms[0] == "post-quantum secure messaging"
    assert "post-quantum Signal protocol" in terms  # the expansion arrived
    assert "Secure messaging" not in terms  # the generic name never became a query


# ── The shipped taxonomy and configs ────────────────────────────────────────


def test_shipped_taxonomy_loads_and_is_well_formed():
    taxonomy = load_taxonomy(REPO / "config" / "taxonomy.yaml")
    pairs = taxonomy.all_subcategories()
    assert len(taxonomy.categories) == 10
    names = [s.name for _, s in pairs]
    assert len(names) == len(set(names)), "duplicate subcategory names"
    for _, sub in pairs:
        terms = sub.search_terms()
        assert len(terms) >= 3, f"{sub.name!r} has too few search terms"
        assert all(len(t) >= 3 for t in terms), f"{sub.name!r} has a degenerate search term"


@pytest.mark.parametrize("name", ["ci.yaml", "example.yaml"])
def test_shipped_configs_load(name: str):
    config = load_config(REPO / "config" / name)
    assert config.sources.iacr_eprint.enabled is True
    assert "cs.CR" in (config.sources.arxiv.arxiv_categories or [])
    # Papers with Code was retired in 2025; the adapter stays but is off.
    assert config.sources.papers_with_code.enabled is False
