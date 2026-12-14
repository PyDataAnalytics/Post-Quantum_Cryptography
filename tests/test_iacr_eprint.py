"""Tests for the IACR ePrint source.

ePrint has no search API, so this adapter harvests over OAI-PMH once per run
and matches records locally. The tests cover the three things that can go
wrong with that design: parsing untrusted XML, local matching, and the
harvest lifecycle (pagination, once-per-run, graceful failure).
"""

from __future__ import annotations

import pytest

respx = pytest.importorskip("respx", reason="respx required for source HTTP tests")
import httpx  # noqa: E402

from pqc_retrieval.config import SourceConfig  # noqa: E402
from pqc_retrieval.models import Subcategory  # noqa: E402
from pqc_retrieval.sources.iacr_eprint import (  # noqa: E402
    IacrEprintSource,
    _Record,
    match_score,
    parse_oai_page,
)

OAI_URL = "https://eprint.iacr.org/oai"


def _record_xml(
    eprint_id: str,
    title: str,
    abstract: str,
    subjects: tuple[str, ...] = (),
    creators: tuple[str, ...] = ("Alice Example", "Bob Example"),
    deleted: bool = False,
) -> str:
    status = ' status="deleted"' if deleted else ""
    metadata = ""
    if not deleted:
        metadata = (
            "<metadata>"
            '<oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/"'
            ' xmlns:dc="http://purl.org/dc/elements/1.1/">'
            f"<dc:title>{title}</dc:title>"
            + "".join(f"<dc:creator>{c}</dc:creator>" for c in creators)
            + "".join(f"<dc:subject>{s}</dc:subject>" for s in subjects)
            + "<dc:description>short note</dc:description>"
            + f"<dc:description>{abstract}</dc:description>"
            + "<dc:date>2025-03-14T10:00:00Z</dc:date>"
            + f"<dc:identifier>https://eprint.iacr.org/{eprint_id}</dc:identifier>"
            + "</oai_dc:dc></metadata>"
        )
    return (
        f"<record><header{status}>"
        f"<identifier>oai:eprint.iacr.org:{eprint_id}</identifier>"
        "<datestamp>2025-03-14T10:00:00Z</datestamp></header>"
        f"{metadata}</record>"
    )


def _page(records: list[str], token: str | None = None) -> str:
    token_xml = f"<resumptionToken>{token}</resumptionToken>" if token else "<resumptionToken/>"
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
        "<responseDate>2025-03-15T00:00:00Z</responseDate>"
        '<request verb="ListRecords">https://eprint.iacr.org/oai</request>'
        f"<ListRecords>{''.join(records)}{token_xml}</ListRecords>"
        "</OAI-PMH>"
    )


ABSTRACT = (
    "We present a first-order masked implementation of Kyber decapsulation and evaluate its "
    "resistance to power side-channel analysis on a Cortex-M4 microcontroller, reporting the "
    "overhead of each countermeasure and the number of traces needed for key recovery."
)

SIDE_CHANNEL = Subcategory(
    name="Side-channel attacks",
    search_name="side-channel attacks on post-quantum cryptography",
    keywords=["side-channel analysis of Kyber", "masking lattice-based cryptography"],
)


@pytest.fixture
def source() -> IacrEprintSource:
    return IacrEprintSource(
        SourceConfig(enabled=True, max_candidates_per_subcategory=5, harvest_days=30),
        timeout_seconds=5,
    )


# ── Parsing ─────────────────────────────────────────────────────────────────


def test_parse_extracts_fields_and_token():
    xml = _page(
        [_record_xml("2025/0123", "Masking Kyber", ABSTRACT, subjects=("side-channel", "Kyber"))],
        token="abc123",
    )
    records, token = parse_oai_page(xml)
    assert token == "abc123"
    (r,) = records
    assert r.eprint_id == "2025/0123"
    assert r.title == "Masking Kyber"
    assert r.abstract == ABSTRACT  # the longest dc:description, not the note
    assert r.authors == ["Alice Example", "Bob Example"]
    assert r.subjects == ["side-channel", "Kyber"]
    assert r.date.startswith("2025-03-14")


def test_parse_skips_deleted_and_untitled_records():
    xml = _page(
        [
            _record_xml("2025/0001", "", ABSTRACT),
            _record_xml("2025/0002", "Gone", ABSTRACT, deleted=True),
            _record_xml("2025/0003", "Kept", ABSTRACT),
        ]
    )
    records, token = parse_oai_page(xml)
    assert [r.eprint_id for r in records] == ["2025/0003"]
    assert token is None


def test_parse_no_records_match_is_empty_not_error():
    xml = (
        '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
        '<error code="noRecordsMatch">nothing</error></OAI-PMH>'
    )
    assert parse_oai_page(xml) == ([], None)


def test_parse_other_oai_error_raises():
    xml = (
        '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
        '<error code="badArgument">nope</error></OAI-PMH>'
    )
    with pytest.raises(ValueError, match="badArgument"):
        parse_oai_page(xml)


@pytest.mark.parametrize(
    "payload",
    [
        '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]><x>&a;</x>',
        '<?xml version="1.0"?><!DOCTYPE x SYSTEM "http://evil.example/x.dtd"><x/>',
        # a DOCTYPE pushed past any fixed-size prefix by padding
        '<?xml version="1.0"?><!--' + "x" * 6000 + '--><!DOCTYPE x [<!ENTITY a "aa">]><x>&a;</x>',
        "<?xml version='1.0'?>" + " " * 5000 + '<!DOCTYPE x SYSTEM "file:///etc/passwd"><x/>',
    ],
)
def test_parse_refuses_dtd_and_entities(payload: str):
    """Entity-expansion and external-entity payloads are rejected before parsing."""
    with pytest.raises(ValueError, match="DTD/entity"):
        parse_oai_page(payload)


def test_parse_refuses_oversized_response():
    with pytest.raises(ValueError, match="too large"):
        parse_oai_page(_page([]), max_bytes=10)


# ── Local matching ──────────────────────────────────────────────────────────


def _rec(title: str, abstract: str = "", subjects: tuple[str, ...] = ()) -> _Record:
    return _Record("2025/0100", title, abstract, [], list(subjects), None)


def test_match_title_outranks_keywords_outranks_abstract():
    terms = ["syndrome decoding"]
    in_title = match_score(_rec("Faster syndrome decoding"), terms)
    in_subject = match_score(_rec("X", subjects=("syndrome decoding",)), terms)
    in_abstract = match_score(_rec("X", abstract="We study syndrome decoding."), terms)
    assert in_title > in_subject > in_abstract > 0


def test_match_is_whole_phrase_not_substring():
    """'LMS' must not match inside 'films'; 'HQC' must not match 'HQCX'."""
    assert match_score(_rec("Thin films for photonics"), ["LMS"]) == 0
    assert match_score(_rec("The HQCX benchmark"), ["HQC"]) == 0
    assert match_score(_rec("Side channels in HQC decoding"), ["HQC"]) > 0


def test_match_normalises_case_and_dashes():
    # U+2011 non-breaking hyphen in the title, ASCII hyphen in the term
    assert match_score(_rec("POST‑QUANTUM  TLS in practice"), ["post-quantum TLS"]) > 0


def test_match_all_words_fallback_is_weak_and_needs_every_word():
    terms = ["post-quantum certificate lifecycle"]
    full = _rec("X", abstract="Managing the lifecycle of a post-quantum certificate fleet.")
    partial = _rec("X", abstract="A post-quantum certificate format.")
    assert 0 < match_score(full, terms) < 1
    assert match_score(partial, terms) == 0


def test_match_unrelated_record_scores_zero():
    assert match_score(_rec("Zero-knowledge proofs for elections", "Voting."), ["BKZ"]) == 0


# ── Harvest lifecycle ───────────────────────────────────────────────────────


@pytest.mark.asyncio
@respx.mock
async def test_fetch_returns_matching_papers(source: IacrEprintSource):
    respx.get(url__startswith=OAI_URL).mock(
        return_value=httpx.Response(
            200,
            text=_page(
                [
                    _record_xml("2025/0123", "Side-channel analysis of Kyber", ABSTRACT),
                    _record_xml("2025/0456", "A note on pairings", "Pairings. " * 30),
                ]
            ),
        )
    )
    papers = await source.fetch(SIDE_CHANNEL)
    assert [p.title for p in papers] == ["Side-channel analysis of Kyber"]
    p = papers[0]
    assert p.source == "iacr_eprint"
    assert str(p.url) == "https://eprint.iacr.org/2025/0123"
    assert str(p.pdf_url) == "https://eprint.iacr.org/2025/0123.pdf"
    assert p.year == 2025
    assert p.venue == "IACR Cryptology ePrint Archive"
    assert p.doi is None and p.citation_count is None
    assert len(p.content_hash) == 64


@pytest.mark.asyncio
@respx.mock
async def test_harvest_follows_resumption_tokens(source: IacrEprintSource):
    pages = [
        httpx.Response(
            200,
            text=_page(
                [_record_xml("2025/0001", "Masking lattice-based cryptography", ABSTRACT)], "t2"
            ),
        ),
        httpx.Response(
            200, text=_page([_record_xml("2025/0002", "Side-channel analysis of Kyber", ABSTRACT)])
        ),
    ]
    route = respx.get(url__startswith=OAI_URL).mock(side_effect=pages)
    papers = await source.fetch(SIDE_CHANNEL)
    assert {str(p.url)[-9:] for p in papers} == {"2025/0001", "2025/0002"}
    assert route.call_count == 2
    first, second = (call.request.url.params for call in route.calls)
    assert first["metadataPrefix"] == "oai_dc" and "from" in first
    # Per the protocol a resumption request carries the token and nothing else.
    assert dict(second) == {"verb": "ListRecords", "resumptionToken": "t2"}


@pytest.mark.asyncio
@respx.mock
async def test_harvest_happens_once_per_run(source: IacrEprintSource):
    route = respx.get(url__startswith=OAI_URL).mock(
        return_value=httpx.Response(
            200, text=_page([_record_xml("2025/0123", "Side-channel analysis of Kyber", ABSTRACT)])
        )
    )
    for _ in range(3):
        assert len(await source.fetch(SIDE_CHANNEL)) == 1
    other = Subcategory(name="Isogeny-based cryptography", keywords=["CSIDH"])
    assert await source.fetch(other) == []
    assert route.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_failed_harvest_returns_empty_and_is_not_retried_per_subcategory(
    source: IacrEprintSource,
):
    route = respx.get(url__startswith=OAI_URL).mock(return_value=httpx.Response(404, text="no"))
    assert await source.fetch(SIDE_CHANNEL) == []
    calls_after_first = route.call_count
    assert await source.fetch(SIDE_CHANNEL) == []
    assert route.call_count == calls_after_first  # no second harvest attempt


@pytest.mark.asyncio
@respx.mock
async def test_malformed_xml_returns_empty(source: IacrEprintSource):
    respx.get(url__startswith=OAI_URL).mock(return_value=httpx.Response(200, text="<not-xml"))
    assert await source.fetch(SIDE_CHANNEL) == []


@pytest.mark.asyncio
@respx.mock
async def test_partial_harvest_is_kept_when_a_later_page_fails(source: IacrEprintSource):
    respx.get(url__startswith=OAI_URL).mock(
        side_effect=[
            httpx.Response(
                200,
                text=_page(
                    [_record_xml("2025/0001", "Side-channel analysis of Kyber", ABSTRACT)], "t2"
                ),
            ),
            httpx.Response(200, text="<broken"),
        ]
    )
    papers = await source.fetch(SIDE_CHANNEL)
    assert len(papers) == 1


@pytest.mark.asyncio
@respx.mock
async def test_respects_candidate_cap_and_ranks_best_first():
    source = IacrEprintSource(
        SourceConfig(enabled=True, max_candidates_per_subcategory=2), timeout_seconds=5
    )
    respx.get(url__startswith=OAI_URL).mock(
        return_value=httpx.Response(
            200,
            text=_page(
                [
                    _record_xml(
                        "2025/0001", "A survey", "We discuss side-channel analysis of Kyber."
                    ),
                    _record_xml("2025/0002", "Side-channel analysis of Kyber", ABSTRACT),
                    _record_xml("2025/0003", "Side-channel analysis of Kyber, revisited", ABSTRACT),
                ]
            ),
        )
    )
    papers = await source.fetch(SIDE_CHANNEL)
    # Title hits beat the abstract-only hit; the newer report wins the tie.
    assert [str(p.url)[-4:] for p in papers] == ["0003", "0002"]


@pytest.mark.asyncio
@respx.mock
async def test_disabled_source_makes_no_request():
    source = IacrEprintSource(SourceConfig(enabled=False), timeout_seconds=5)
    route = respx.get(url__startswith=OAI_URL).mock(
        return_value=httpx.Response(200, text=_page([]))
    )
    assert await source.fetch(SIDE_CHANNEL) == []
    assert route.call_count == 0


@pytest.mark.asyncio
@respx.mock
async def test_base_url_override_is_used():
    source = IacrEprintSource(
        SourceConfig(enabled=True, base_url="https://mirror.example.org/oai"), timeout_seconds=5
    )
    route = respx.get(url__startswith="https://mirror.example.org/oai").mock(
        return_value=httpx.Response(200, text=_page([]))
    )
    assert await source.fetch(SIDE_CHANNEL) == []
    assert route.call_count == 1
