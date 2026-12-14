"""Keep credentials and contact addresses out of logs.

Several sources authenticate or identify themselves through the URL query
string (SerpAPI ``api_key=``, Unpaywall ``email=``).
httpx puts the full request URL into its INFO request log and into the text
of every ``HTTPStatusError``, and the pipeline logs ``error=str(e)`` on a
failed fetch. On the discovery pod that output is streamed straight into the
GitHub Actions log, which is world-readable for a public repository.

GitHub masks a secret only where the exact stored value appears. A value that
has been URL-encoded (``name%40example.org``) does not match and is printed
in clear, so masking is not a defence here: the values have to be removed
before they are written.
"""

from __future__ import annotations

import logging
import re
from collections.abc import MutableMapping
from typing import Any

REDACTED = "[redacted]"

# Query parameters whose value must never be logged. Matched case-insensitively
# as a whole parameter name directly after ?, & or ;.
_SENSITIVE_PARAMS = (
    "api_key",
    "apikey",
    "api-key",
    "key",
    "token",
    "access_token",
    "mailto",
    "email",
    "secret",
    "password",
)
_QUERY_VALUE = re.compile(
    r"(?i)(?P<lead>[?&;](?:" + "|".join(re.escape(p) for p in _SENSITIVE_PARAMS) + r")=)"
    r"(?:\[redacted\]|[^&;\s'\"<>#)\]]*)"  # an already-scrubbed value is left as it is
)
# "User-Agent: tool (mailto:someone@example.org)" style contact strings.
_MAILTO = re.compile(r"(?i)(mailto:)(?:\[redacted\]|[^\s'\"<>)\]]+)")


def redact(text: str) -> str:
    """Return *text* with sensitive query-parameter values replaced."""
    if not text or ("=" not in text and "mailto:" not in text.lower()):
        return text
    text = _QUERY_VALUE.sub(lambda m: m.group("lead") + REDACTED, text)
    return _MAILTO.sub(lambda m: m.group(1) + REDACTED, text)


def _redact_value(value: Any) -> Any:
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, (list, tuple)):
        return type(value)(_redact_value(v) for v in value)
    if isinstance(value, dict):
        return {k: _redact_value(v) for k, v in value.items()}
    return value


def redact_event(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """structlog processor: scrub every string in the event before rendering."""
    for key in list(event_dict):
        event_dict[key] = _redact_value(event_dict[key])
    return event_dict


class RedactingFilter(logging.Filter):
    """stdlib logging filter: scrub the fully formatted message.

    Covers third-party loggers (httpx, httpcore, tenacity) that never pass
    through structlog. Formatting happens here so that URL objects passed as
    ``%s`` arguments are scrubbed too.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # a malformed log call must not take the run down
            return True
        cleaned = redact(message)
        if cleaned != message:
            record.msg = cleaned
            record.args = None
        return True


def install_log_redaction() -> None:
    """Attach the redacting filter to every root handler and quiet httpx.

    httpx logs one INFO line per request containing the complete URL. Those
    lines add nothing the pipeline's own events do not already say, so they
    are raised to WARNING; the filter stays as the backstop for anything
    that still carries a URL (retries, warnings, tracebacks).
    """
    for handler in logging.getLogger().handlers:
        if not any(isinstance(f, RedactingFilter) for f in handler.filters):
            handler.addFilter(RedactingFilter())
    for noisy in ("httpx", "httpcore"):
        logger = logging.getLogger(noisy)
        # Set explicitly (not "if the effective level is lower"): the effective
        # level follows the root logger, which a caller may lower afterwards.
        logger.setLevel(max(logger.level, logging.WARNING))
