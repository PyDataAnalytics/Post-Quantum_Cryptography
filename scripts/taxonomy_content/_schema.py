"""Authoring helper for subcategory definitions.

Every topic in the taxonomy is described with one `topic(...)` call. The
helper only shapes the data - Pass A (`scripts/pass_a_cleanup_and_type.py`)
validates it against `config/taxonomy.yaml` and writes the YAML.
"""

from __future__ import annotations

# What kind of thing a topic is. Used by the matcher as a coarse prior and
# checked by tests/test_adjacencies.py.
NATURES = (
    "foundational",  # background theory: quantum computing, mathematics
    "construction",  # schemes, primitive families, standardized algorithms
    "cryptanalytic",  # attacks, proofs and security estimation
    "protocol",  # protocols, applications and hybrid designs
    "engineering",  # implementation and performance
    "governance",  # migration, risk, policy and compliance
    "frontier",  # emerging research directions
)

CONFIDENCE = ("low", "medium", "high")  # how settled the topic's boundary is
POPULATION = ("empty", "light", "moderate", "heavy")

Element = tuple[str, str]  # (population, notes)


def topic(
    name: str,
    *,
    nature: str,
    confidence: str,
    one_line: str,
    applies_when: list[str],
    does_not_apply_when: list[str],
    user_signals: list[str],
    similar: list[str] | None = None,
    related: list[str] | None = None,
    threat: Element,
    event: Element,
    artifacts: Element,
    controls: Element,
    standards: Element,
    research: Element,
) -> dict:
    """One subcategory definition.

    similar:  close topics a matcher might reasonably pick instead (symmetric;
              each pair needs a line in scripts/disambiguation_content.py)
    related:  connected but clearly distinct topics worth mentioning
    The six elements describe the topic's material: the threat picture, notable
    events, operational artifacts (code, tools, data), mitigations / controls,
    regulatory and standards documents, and the research literature.
    """
    if nature not in NATURES:
        raise ValueError(f"{name}: unknown nature {nature!r}")
    if confidence not in CONFIDENCE:
        raise ValueError(f"{name}: unknown confidence {confidence!r}")
    elements = {}
    for key, (population, notes) in (
        ("threat", threat),
        ("event", event),
        ("operational_artifacts", artifacts),
        ("mitigations_controls", controls),
        ("regulatory_standards", standards),
        ("research", research),
    ):
        if population not in POPULATION:
            raise ValueError(f"{name}: unknown population {population!r} for {key}")
        elements[key] = {"population": population, "notes": notes}
    return {
        "name": name,
        "nature": nature,
        "confidence": confidence,
        "one_line": one_line,
        "applies_when": list(applies_when),
        "does_not_apply_when": list(does_not_apply_when),
        "user_signals": list(user_signals),
        "adjacent_to": {"similar": list(similar or []), "related": list(related or [])},
        "elements": elements,
    }
