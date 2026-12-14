"""Credentials and contact addresses must never reach the log.

The discovery pod's log is streamed into a GitHub Actions log, which anyone can
read on a public repository. GitHub masks only the exact stored secret, so a
URL-encoded e-mail (`%40`) or a key inside an exception message has to be
removed by the application itself.
"""

from __future__ import annotations

import io
import json
import logging

import httpx
import pytest
import respx
import structlog

from pqc_retrieval.cli import _setup_logging
from pqc_retrieval.redact import REDACTED, RedactingFilter, redact, redact_event

KEY = "SERPKEY1234567890"
EMAIL_RAW = "owner@lab.example"
EMAIL_ENC = "owner%40lab.example"


@pytest.mark.parametrize(
    "text",
    [
        f"https://serpapi.com/search?engine=google_scholar&q=HQC&num=20&api_key={KEY}",
        f"https://api.openalex.org/works?search=x&mailto={EMAIL_ENC}&per-page=20",
        f"https://api.unpaywall.org/v2/10.1000/xyz?email={EMAIL_ENC}",
        f"Client error '401 Unauthorized' for url 'https://serpapi.com/search?api_key={KEY}'",
        f"GET /x?token={KEY}&a=1 failed; retrying /y?access_token={KEY}",
        f"User-Agent: pqc-retrieval (mailto:{EMAIL_RAW})",
        f"https://example.org/?API_KEY={KEY}",  # parameter names are case-insensitive
    ],
)
def test_redact_removes_sensitive_values(text: str):
    cleaned = redact(text)
    assert KEY not in cleaned
    assert EMAIL_RAW not in cleaned and EMAIL_ENC not in cleaned
    assert REDACTED in cleaned


def test_redact_is_idempotent():
    """The filter can sit on several handlers; a second pass must change nothing."""
    once = redact(f"https://x.example/?api_key={KEY}&email={EMAIL_ENC} (mailto:{EMAIL_RAW})")
    assert redact(once) == once
    assert once.count(REDACTED) == 3


def test_redact_keeps_the_rest_of_the_url():
    url = f"https://api.openalex.org/works?search=lattice&mailto={EMAIL_ENC}&per-page=20"
    assert redact(url) == (
        f"https://api.openalex.org/works?search=lattice&mailto={REDACTED}&per-page=20"
    )


@pytest.mark.parametrize(
    "text",
    [
        "fetched 20 papers for ML-KEM",
        "https://eprint.iacr.org/oai?verb=ListRecords&metadataPrefix=oai_dc&from=2025-01-01",
        "monkey=banana&turnkey=1",  # 'key' only counts as a whole parameter name
        "",
    ],
)
def test_redact_leaves_harmless_text_alone(text: str):
    assert redact(text) == text


def test_structlog_processor_scrubs_nested_values():
    event = {
        "event": "source_failed",
        "error": f"for url 'https://serpapi.com/search?api_key={KEY}'",
        "urls": [f"https://x.example/?email={EMAIL_ENC}", "https://ok.example/"],
        "detail": {"url": f"https://x.example/?mailto={EMAIL_ENC}"},
        "count": 3,
    }
    out = json.dumps(redact_event(None, "warning", event))
    assert KEY not in out and EMAIL_ENC not in out
    assert '"count": 3' in out and "https://ok.example/" in out


def test_logging_filter_scrubs_formatted_arguments():
    """httpx logs 'HTTP Request: %s %s ...' with the URL as an argument."""
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.addFilter(RedactingFilter())
    logger = logging.getLogger("test_redact.filter")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    try:
        url = httpx.URL("https://api.unpaywall.org/v2/10.1/x", params={"email": EMAIL_RAW})
        logger.info('HTTP Request: %s %s "%s"', "GET", url, "HTTP/1.1 200 OK")
    finally:
        logger.removeHandler(handler)
    line = stream.getvalue()
    assert "api.unpaywall.org/v2/10.1/x" in line
    assert EMAIL_RAW not in line and EMAIL_ENC not in line


@respx.mock
def test_cli_logging_setup_keeps_request_urls_out_of_the_log(capsys, caplog):
    """End to end: a failed request made under the CLI's logging configuration."""
    httpx_logger = logging.getLogger("httpx")
    saved_level = httpx_logger.level
    respx.get(url__startswith="https://serpapi.com").mock(return_value=httpx.Response(401))
    try:
        _setup_logging("INFO")
        log = structlog.get_logger()
        with caplog.at_level(logging.DEBUG):
            try:
                r = httpx.get(
                    "https://serpapi.com/search",
                    params={"q": "HQC", "api_key": KEY, "email": EMAIL_RAW},
                )
                r.raise_for_status()
            except httpx.HTTPStatusError as e:
                log.warning("scholar_fetch_failed", subcategory="HQC", error=str(e))
    finally:
        structlog.reset_defaults()
        httpx_logger.setLevel(saved_level)

    captured = capsys.readouterr()
    everything = captured.out + captured.err + caplog.text
    assert "scholar_fetch_failed" in everything  # the event itself is still logged
    assert KEY not in everything
    assert EMAIL_RAW not in everything and EMAIL_ENC not in everything
    # httpx's per-request INFO line (which carries the full URL) is switched off
    assert not [r for r in caplog.records if r.name == "httpx" and r.levelno < logging.WARNING]
