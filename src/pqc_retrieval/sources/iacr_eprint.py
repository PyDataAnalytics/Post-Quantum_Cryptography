"""
IACR Cryptology ePrint Archive source.

ePrint (https://eprint.iacr.org) is the primary preprint venue for
cryptography: most post-quantum results appear there first, often months
before - or instead of - arXiv. It has no search API. What it does publish
for metadata harvesters are RSS/Atom feeds and an OAI-PMH endpoint (both are
described at https://eprint.iacr.org/rss; the metadata is CC0 and harvesters
are asked to poll no more than once a day).

So this adapter works differently from the search-backed sources:

1. Once per run it harvests recent records over OAI-PMH (`ListRecords`,
   Dublin Core, `from=<today - harvest_days>`), following resumption tokens
   up to a hard page / record budget.
2. Each `fetch(subcategory)` then matches the harvested records *locally*
   against the subcategory's search terms and returns the best
   `max_candidates_per_subcategory`.

One harvest serves every subcategory in the run, so the load on the archive
is a handful of requests per run however large the taxonomy is.

Local matching is deliberately simple and conservative: whole-phrase hits in
the title, keywords or abstract, plus a weak "all words present" fallback.
It only has to produce *candidates* - the screener and the judge decide
relevance, exactly as they do for every other source.

Security: the OAI response is untrusted XML. Before parsing we cap its size
and refuse any document that declares a DTD or an entity, which removes
entity-expansion and external-entity attacks without adding a dependency.
Record fields then pass through `safe_text` and the `Paper` model like any
other source's.

API docs: https://www.openarchives.org/OAI/openarchivesprotocol.html
"""

from __future__ import annotations

import asyncio
import re
import xml.etree.ElementTree as ET  # noqa: S405 - guarded by _reject_unsafe_xml below
from dataclasses import dataclass, field
from datetime import timedelta

import structlog

from ..config import SourceConfig
from ..models import Paper, Subcategory
from .base import PaperSource, retryable, safe_text

log = structlog.get_logger()

_OAI = "{http://www.openarchives.org/OAI/2.0/}"
_DC = "{http://purl.org/dc/elements/1.1/}"

# ePrint report numbers look like 2024/1234.
_EPRINT_ID_RE = re.compile(r"(?<!\d)((?:19|20)\d{2})/(\d{3,6})(?!\d)")
_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+'\-]*")
_DASHES = str.maketrans(dict.fromkeys("‐‑‒–—−", "-"))

# Words that carry no signal in the "all words present" fallback.
_STOP = frozenset(
    "a an and are as at be by for from in into is of on or the to with without".split()
)


def _norm(text: str) -> str:
    """Lower-case, unify dash variants, collapse whitespace."""
    return " ".join(text.translate(_DASHES).lower().split())


@dataclass
class _Record:
    """One harvested ePrint report, with pre-normalised text for matching."""

    eprint_id: str  # "2024/1234"
    title: str
    abstract: str
    authors: list[str]
    subjects: list[str]
    date: str | None
    title_n: str = ""
    abstract_n: str = ""
    subjects_n: str = ""
    tokens: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        self.title_n = _norm(self.title)
        self.abstract_n = _norm(self.abstract)
        self.subjects_n = _norm(" ; ".join(self.subjects))
        self.tokens = frozenset(
            _TOKEN_RE.findall(f"{self.title_n} {self.subjects_n} {self.abstract_n}")
        )

    @property
    def sort_key(self) -> tuple[int, int]:
        year, _, number = self.eprint_id.partition("/")
        return (int(year), int(number))


_DTD_MARKUP = re.compile(r"<!(?:doctype|entity)", re.IGNORECASE)


def _reject_unsafe_xml(xml_text: str, max_bytes: int) -> None:
    """Refuse oversized documents and anything that declares a DTD or entity.

    The whole document is scanned, not just its head: a DOCTYPE may legally
    follow any amount of comments and whitespace, so a prefix check can be
    padded past. Element text cannot trip this by accident, because a literal
    "<" in character data is always written as "&lt;".
    """
    if len(xml_text) > max_bytes:
        raise ValueError(f"OAI response too large ({len(xml_text)} chars)")
    if _DTD_MARKUP.search(xml_text):
        raise ValueError("OAI response declares a DTD/entity; refusing to parse")


def parse_oai_page(xml_text: str, max_bytes: int = 30_000_000) -> tuple[list[_Record], str | None]:
    """Parse one OAI-PMH ListRecords page into records + the resumption token.

    Deleted records and records without a recognisable ePrint number or a
    title are skipped. An OAI `noRecordsMatch` error is an empty page, not a
    failure. Any other OAI error raises ValueError.
    """
    _reject_unsafe_xml(xml_text, max_bytes)
    root = ET.fromstring(xml_text)  # noqa: S314 - DTD/entity declarations rejected above

    err = root.find(f"{_OAI}error")
    if err is not None:
        if err.get("code") == "noRecordsMatch":
            return [], None
        raise ValueError(f"OAI error {err.get('code')!r}: {(err.text or '').strip()[:200]}")

    records: list[_Record] = []
    for rec in root.iter(f"{_OAI}record"):
        header = rec.find(f"{_OAI}header")
        if header is None or header.get("status") == "deleted":
            continue
        metadata = rec.find(f"{_OAI}metadata")
        if metadata is None:
            continue

        fields: dict[str, list[str]] = {}
        for el in metadata.iter():
            if el.tag.startswith(_DC) and el.text and el.text.strip():
                fields.setdefault(el.tag[len(_DC) :], []).append(el.text.strip())

        # The report number lives in the OAI identifier and/or a dc:identifier URL.
        candidates = [header.findtext(f"{_OAI}identifier") or "", *fields.get("identifier", [])]
        match = next((m for c in candidates if (m := _EPRINT_ID_RE.search(c))), None)
        if match is None:
            continue
        eprint_id = f"{match.group(1)}/{match.group(2)}"

        title = safe_text(" ".join((fields.get("title") or [""])[0].split()), 500)
        if not title:
            continue
        # ePrint may carry more than one description (abstract + note); the
        # abstract is the longest.
        abstract = max(fields.get("description") or [""], key=len)
        abstract = safe_text(" ".join(abstract.split()), 10_000)
        authors = [safe_text(a, 200) for a in fields.get("creator", [])][:200]
        subjects = [safe_text(s, 200) for s in fields.get("subject", [])][:50]
        date = next((d for d in fields.get("date", []) if d[:4].isdigit()), None)

        records.append(
            _Record(
                eprint_id=eprint_id,
                title=title,
                abstract=abstract,
                authors=[a for a in authors if a],
                subjects=[s for s in subjects if s],
                date=date,
            )
        )

    token_el = root.find(f".//{_OAI}resumptionToken")
    token = (token_el.text or "").strip() if token_el is not None else ""
    return records, (token or None)


def _has_phrase(haystack: str, phrase: str) -> bool:
    """Whole-phrase containment: 'lms' must not match inside 'films'."""
    start = haystack.find(phrase)
    while start != -1:
        end = start + len(phrase)
        before_ok = start == 0 or not haystack[start - 1].isalnum()
        after_ok = end == len(haystack) or not haystack[end].isalnum()
        if before_ok and after_ok:
            return True
        start = haystack.find(phrase, start + 1)
    return False


def match_score(record: _Record, terms: list[str]) -> float:
    """Score one record against a subcategory's search terms.

    Per term: 3 for a phrase hit in the title, 2 in the author keywords,
    1 in the abstract; otherwise 0.5 if every significant word of a
    multi-word term appears somewhere in the record. 0 means "not a candidate".
    """
    score = 0.0
    for term in terms:
        t = _norm(term)
        if len(t) < 3:
            continue
        if _has_phrase(record.title_n, t):
            score += 3.0
        elif _has_phrase(record.subjects_n, t):
            score += 2.0
        elif _has_phrase(record.abstract_n, t):
            score += 1.0
        else:
            words = [w for w in _TOKEN_RE.findall(t) if w not in _STOP and len(w) > 2]
            if len(words) >= 2 and all(w in record.tokens for w in words):
                score += 0.5
    return score


class IacrEprintSource(PaperSource):
    name = "iacr_eprint"
    base_url = "https://eprint.iacr.org/oai"

    DEFAULT_HARVEST_DAYS = 365
    # Hard budgets on a single harvest. ePrint publishes roughly 2-3k reports
    # a year, so these bound a multi-year window without ever being the
    # normal stopping condition for the default one-year harvest.
    MAX_PAGES = 100
    MAX_RECORDS = 10_000

    def __init__(self, config: SourceConfig, timeout_seconds: int = 30) -> None:
        super().__init__(config, timeout_seconds)
        if config.base_url:
            self.base_url = config.base_url
        # Harvest cache. Sources are built once per run and shared by every
        # subcategory, so an instance-level cache is "once per run".
        self._records: list[_Record] | None = None
        self._lock = asyncio.Lock()

    async def fetch(self, subcategory: Subcategory) -> list[Paper]:
        if not self.config.enabled or self.config.max_candidates_per_subcategory == 0:
            return []

        records = await self._ensure_harvested()
        if not records:
            return []

        terms = subcategory.search_terms()
        scored = [(match_score(r, terms), r) for r in records]
        hits = [(s, r) for s, r in scored if s > 0]
        # Best match first; newest report breaks ties (deterministic).
        hits.sort(key=lambda sr: (-sr[0], -sr[1].sort_key[0], -sr[1].sort_key[1]))

        papers: list[Paper] = []
        for _, record in hits[: self.config.max_candidates_per_subcategory]:
            try:
                papers.append(self._record_to_paper(record))
            except Exception as e:
                # One bad record never kills the batch
                log.debug("eprint_record_invalid", eprint_id=record.eprint_id, error=str(e))
        return papers

    # ── internals ───────────────────────────────────────────────────────────

    async def _ensure_harvested(self) -> list[_Record]:
        """Harvest on first use; later calls (and concurrent ones) reuse it.

        A failed harvest is cached as empty for the rest of the run: we do not
        re-hit the archive once per subcategory after it has told us no.
        """
        async with self._lock:
            if self._records is None:
                try:
                    self._records = await self._harvest()
                except Exception as e:
                    log.warning("eprint_harvest_failed", error=str(e))
                    self._records = []
            return self._records

    async def _harvest(self) -> list[_Record]:
        days = self.config.harvest_days or self.DEFAULT_HARVEST_DAYS
        since = (self.now() - timedelta(days=days)).date().isoformat()
        params: dict[str, str] = {"verb": "ListRecords", "metadataPrefix": "oai_dc", "from": since}

        by_id: dict[str, _Record] = {}
        for page_no in range(1, self.MAX_PAGES + 1):
            try:
                xml_text = await self._get(params)
                page, token = parse_oai_page(xml_text)
            except Exception as e:
                if not by_id:
                    raise
                # Keep what we already have; a partial harvest still yields candidates.
                log.warning("eprint_harvest_truncated", page=page_no, error=str(e))
                break
            for record in page:
                by_id[record.eprint_id] = record  # later datestamp wins
            if not token or len(by_id) >= self.MAX_RECORDS:
                break
            # Per the protocol, a resumption request carries the token only.
            params = {"verb": "ListRecords", "resumptionToken": token}

        log.info("eprint_harvested", records=len(by_id), since=since)
        return list(by_id.values())

    @retryable
    async def _get(self, params: dict[str, str]) -> str:
        async with self.http_client() as client:
            r = await client.get(self.base_url, params=params, headers={"Accept": "text/xml"})
            r.raise_for_status()
            return r.text

    def _record_to_paper(self, record: _Record) -> Paper:
        url = f"https://eprint.iacr.org/{record.eprint_id}"
        return Paper(
            title=record.title,
            abstract=record.abstract,
            authors=record.authors,
            # The report number's year is the submission year - more reliable
            # than dc:date, which can reflect a later revision.
            year=int(record.eprint_id.split("/")[0]),
            publication_date=record.date,
            venue="IACR Cryptology ePrint Archive",
            citation_count=None,  # not exposed by the archive
            doi=None,
            arxiv_id=None,
            semantic_scholar_id=None,
            url=url,
            pdf_url=f"{url}.pdf",
            source=self.name,
            fetched_at=self.now(),
            content_hash=self.content_hash(record.eprint_id, record.title, record.abstract),
        )
