"""The site data builder must publish only values of the type the pages expect.

corpus.json is put together from third-party API responses and from a run file
produced on a rented machine. The pages call number methods on some fields and
build links from others, so a value of the wrong type either breaks a page or,
worse, reaches the DOM unescaped. build_data.py is the last step before
publication and forces every field into shape.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_data", _ROOT / "build_data.py")
bd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bd)

HTML = '"><img src=x onerror="alert(1)">'


def _entry(**over):
    e = {
        "key": "doi:10.1/x",
        "title": "A title",
        "authors": ["A", "B", "C", "D"],
        "year": 2025,
        "publication_date": "2025-03-04",
        "venue": "Venue",
        "citation_count": 12,
        "doi": "10.1/x",
        "url": "https://example.org/p",
        "pdf_url": "https://example.org/p.pdf",
        "oa_pdf_url": "",
        "source": "openalex",
    }
    e.update(over)
    return e


PLACEMENT = {"composite_score": 7.5, "llm_relevance": 8, "rationale": "why"}


def test_well_formed_entry_passes_through_unchanged():
    p = bd.paper_for(_entry(), PLACEMENT, {})
    assert p["title"] == "A title"
    assert p["authors"] == ["A", "B", "C"] and p["nAuthors"] == 4
    assert (p["year"], p["citations"], p["score"], p["relevance"]) == (2025, 12, 7.5, 8)
    assert p["published"] == "4 March 2025"
    assert p["url"] == "https://example.org/p" and p["pdf"] == "https://example.org/p.pdf"


@pytest.mark.parametrize("bad", [HTML, "12", None, True, -3, float("nan"), float("inf"), [1]])
def test_citations_are_always_a_non_negative_integer(bad):
    """The pages call citations.toLocaleString(); on a string that returns it verbatim."""
    value = bd.paper_for(_entry(citation_count=bad), PLACEMENT, {})["citations"]
    assert isinstance(value, int) and not isinstance(value, bool) and value >= 0


@pytest.mark.parametrize("bad", [HTML, "7.5", True, float("nan"), {"a": 1}])
def test_scores_are_a_number_or_absent(bad):
    """The pages call score.toFixed(); anything but a number would throw."""
    p = bd.paper_for(_entry(), {"composite_score": bad, "llm_relevance": bad, "rationale": bad}, {})
    assert p["score"] is None and p["relevance"] is None
    assert isinstance(p["rationale"], str)


@pytest.mark.parametrize(
    "bad",
    [
        "javascript:alert(1)",
        "data:text/html,<script>alert(1)</script>",
        "file:///etc/passwd",
        " JavaScript:alert(1)",
        "//evil.example/x",
        ["https://example.org/"],
        None,
    ],
)
def test_only_http_urls_are_published(bad):
    p = bd.paper_for(_entry(url=bad, pdf_url=bad, oa_pdf_url=bad, doi=None), PLACEMENT, {})
    assert p["url"] == "" and p["pdf"] == ""


def test_doi_link_is_the_fallback_landing_page():
    p = bd.paper_for(_entry(url="javascript:alert(1)"), PLACEMENT, {})
    assert p["url"] == "https://doi.org/10.1/x"


def test_wrong_container_types_do_not_break_the_record():
    p = bd.paper_for(_entry(authors=HTML, venue=["x"], title=None, year=HTML), PLACEMENT, {})
    assert p["authors"] == [] and p["nAuthors"] == 0
    assert p["venue"] == "" and p["title"] == "Untitled" and p["year"] is None


@pytest.mark.parametrize("bad", [HTML, "<b>soon</b>", "not a date", "20x5-01-01"])
def test_unparseable_dates_are_dropped_not_echoed(bad):
    """A date the builder cannot parse used to be passed through as-is."""
    assert bd.pub_display(bad) == ""
    assert bd.paper_for(_entry(publication_date=bad), PLACEMENT, {})["published"] == ""


@pytest.mark.parametrize(
    ("iso", "shown"),
    [("2024-11-20", "20 November 2024"), ("2024-11", "November 2024"), ("2024", "2024"), ("", "")],
)
def test_real_dates_still_display(iso, shown):
    assert bd.pub_display(iso) == shown


# ---------- the pages themselves ----------
_FIELD = r"name|title|venue|rationale|model|generated|id|cat|published|overview|point|source|__sub"
_RAW = re.compile(r"\$\{\s*(?:[A-Za-z_.]+\.)?(?:" + _FIELD + r")\s*\}")
# Places where a raw value is correct: plain-text clipboard export, the static
# list of views, and tooltip strings that are escaped as a whole afterwards.
_ALLOWED = (
    "${v.name}",
    "const tip = `",
    "# Post-Quantum Cryptography",
    "- **${p.title}**",
    "@article{",
)


def test_pages_do_not_interpolate_data_fields_unescaped():
    """Guards the sinks fixed in review: every text field goes through esc()."""
    offenders = []
    for page in sorted((_ROOT / "docs").glob("*.html")):
        for no, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            if _RAW.search(line) and not any(marker in line for marker in _ALLOWED):
                offenders.append(f"{page.name}:{no}: {line.strip()[:110]}")
    assert not offenders, "unescaped data in HTML:\n" + "\n".join(offenders)


def test_pages_escape_tooltips_as_a_whole():
    for page in sorted((_ROOT / "docs").glob("*.html")):
        text = page.read_text(encoding="utf-8")
        assert "tip.replace(" not in text, f"{page.name}: tooltip escaped by hand, use esc(tip)"
