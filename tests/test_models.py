"""Tests for strict LLM output validation."""

import pytest
from pydantic import ValidationError

from pqc_retrieval.models import LLMJudgement, Subcategory


def test_valid_judgement():
    j = LLMJudgement(relevance=7.5, rationale="Directly studies the topic.")
    assert j.relevance == 7.5
    assert "Directly" in j.rationale


def test_score_clamped_below_zero():
    with pytest.raises(ValidationError):
        LLMJudgement(relevance=-1.0, rationale="x")


def test_score_clamped_above_ten():
    """A compromised model trying to return 99.9 must be rejected."""
    with pytest.raises(ValidationError):
        LLMJudgement(relevance=99.9, rationale="x")


def test_rationale_length_capped():
    with pytest.raises(ValidationError):
        LLMJudgement(relevance=5.0, rationale="x" * 5000)


def test_rationale_html_stripped():
    j = LLMJudgement(relevance=5.0, rationale="A <script>alert(1)</script> paper.")
    assert "<script>" not in j.rationale
    assert "alert(1)" in j.rationale or "A" in j.rationale


def test_rationale_control_chars_stripped():
    j = LLMJudgement(relevance=5.0, rationale="text\x00with\x07control")
    assert "\x00" not in j.rationale
    assert "\x07" not in j.rationale


def test_extra_fields_in_input_are_ignored():
    """Compromised model adding extra fields shouldn't break parsing."""
    j = LLMJudgement.model_validate({"relevance": 5.0, "rationale": "ok", "command": "rm -rf /"})
    assert j.relevance == 5.0
    # `command` doesn't end up on the model
    assert not hasattr(j, "command")


def test_subcategory_accepts_excludes():
    """Negative anchors field stores list of exclusion phrases."""
    s = Subcategory(
        name="ML-KEM (FIPS 203)",
        keywords=["CRYSTALS-Kyber"],
        excludes=["machine learning papers", "unrelated products named Kyber"],
    )
    assert len(s.excludes) == 2
    assert "machine learning papers" in s.excludes


def test_subcategory_excludes_default_empty():
    s = Subcategory(name="Test")
    assert s.excludes == []


def test_subcategory_excludes_capped():
    """Bounded to keep the judge prompt size predictable."""
    with pytest.raises(ValidationError):
        Subcategory(name="Test", excludes=[f"exclude {i}" for i in range(15)])


# ── search_name / search_terms ──────────────────────────────────────────────


def test_search_terms_default_to_name_then_keywords():
    s = Subcategory(name="Hybrid key exchange", keywords=["hybrid KEM", "X-Wing KEM"])
    assert s.search_terms() == ["Hybrid key exchange", "hybrid KEM", "X-Wing KEM"]


def test_search_name_replaces_name_as_search_seed():
    """A generic display name must not reach the sources when a seed is set."""
    s = Subcategory(
        name="Secure messaging",
        search_name="post-quantum secure messaging",
        keywords=["PQXDH"],
    )
    terms = s.search_terms()
    assert terms == ["post-quantum secure messaging", "PQXDH"]
    assert "Secure messaging" not in terms
    # The canonical name is untouched - the judge and the output still use it.
    assert s.name == "Secure messaging"


def test_search_terms_dedup_case_insensitive_and_order_preserving():
    s = Subcategory(
        name="ML-KEM (FIPS 203)", search_name="ML-KEM", keywords=["ml-kem", "Kyber KEM"]
    )
    assert s.search_terms() == ["ML-KEM", "Kyber KEM"]


def test_search_name_defaults_to_none():
    assert Subcategory(name="Code-based cryptography").search_name is None
