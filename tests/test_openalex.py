"""
Tests for the OpenAlex source — specifically the abstract reconstruction
from inverted-index format, which is the only non-trivial logic in the
adapter and the most likely thing to silently produce garbage if it breaks.
"""

import httpx
import pytest
import respx

from pqc_retrieval.config import SourceConfig
from pqc_retrieval.models import Subcategory
from pqc_retrieval.sources.openalex import OpenAlexSource


def test_reconstruct_abstract_basic():
    """Inverted index → flat text, positions in any order."""
    inverted = {
        "We": [0],
        "propose": [1],
        "a": [2, 5],
        "novel": [3],
        "method": [4],
        "for": [6],
        "evaluation": [7],
    }
    text = OpenAlexSource._reconstruct_abstract(inverted)
    assert text == "We propose a novel method a for evaluation"


def test_reconstruct_abstract_with_repeats():
    """A word appearing at multiple positions reconstructs at each."""
    inverted = {"the": [0, 3], "cat": [1, 4], "sat": [2]}
    text = OpenAlexSource._reconstruct_abstract(inverted)
    assert text == "the cat sat the cat"


def test_reconstruct_abstract_empty_input():
    assert OpenAlexSource._reconstruct_abstract(None) == ""
    assert OpenAlexSource._reconstruct_abstract({}) == ""


def test_reconstruct_abstract_handles_gaps():
    """If positions are sparse, the gaps are dropped (no empty-string leakage)."""
    inverted = {"first": [0], "last": [10]}
    text = OpenAlexSource._reconstruct_abstract(inverted)
    # Empty slots should not appear as visible blanks
    assert text == "first last"


def test_reconstruct_abstract_ignores_garbage_types():
    """A hostile/malformed response shouldn't crash; just produce best-effort text."""
    inverted = {
        "good": [0],
        "bad": "not a list",  # malformed
        "alsogood": [2],
        123: [1],  # non-string key
    }
    text = OpenAlexSource._reconstruct_abstract(inverted)  # type: ignore[arg-type]
    # "good" at 0 and "alsogood" at 2 should be present; bad/123 silently dropped
    assert "good" in text
    assert "alsogood" in text
    assert "bad" not in text


# --------------------------------------------------------------------------- #
# access: free API key in a header (OpenAlex retired the mailto "polite pool"
# in February 2026 and now meters usage per key)
# --------------------------------------------------------------------------- #
KEY = "oa-test-key-1234567890"


def _sub() -> Subcategory:
    return Subcategory(name="HQC", keywords=["HQC KEM"])


@respx.mock
@pytest.mark.asyncio
async def test_api_key_travels_in_a_header_never_in_the_url(monkeypatch):
    monkeypatch.setenv("OPENALEX_API_KEY", KEY)
    monkeypatch.setenv("OPENALEX_MAILTO", "owner@lab.example")  # legacy setting: must be ignored
    route = respx.get(url__startswith="https://api.openalex.org/works").mock(
        return_value=httpx.Response(200, json={"results": []})
    )
    assert await OpenAlexSource(SourceConfig(), 5).fetch(_sub()) == []
    request = route.calls.last.request
    assert request.headers["Authorization"] == f"Bearer {KEY}"
    url = str(request.url)
    assert KEY not in url and "api_key" not in url
    assert "mailto" not in url and "owner" not in url


@respx.mock
@pytest.mark.asyncio
async def test_no_key_means_no_auth_header(monkeypatch):
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    route = respx.get(url__startswith="https://api.openalex.org/works").mock(
        return_value=httpx.Response(200, json={"results": []})
    )
    await OpenAlexSource(SourceConfig(), 5).fetch(_sub())
    assert "Authorization" not in route.calls.last.request.headers


@respx.mock
@pytest.mark.asyncio
async def test_rejected_key_is_a_quiet_miss_and_is_not_logged(monkeypatch, capsys):
    """A 401/429 from OpenAlex must not take the run down or print the key."""
    monkeypatch.setenv("OPENALEX_API_KEY", KEY)
    respx.get(url__startswith="https://api.openalex.org/works").mock(
        return_value=httpx.Response(401, json={"error": "invalid api key"})
    )
    assert await OpenAlexSource(SourceConfig(), 5).fetch(_sub()) == []
    captured = capsys.readouterr()
    assert KEY not in captured.out + captured.err
