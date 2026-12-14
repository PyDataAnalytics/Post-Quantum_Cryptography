"""excerpt_agent.py downloads PDFs from links supplied by third-party APIs.

Those links are untrusted. The agent must only ever request a public web
address, must re-check every redirect hop, and must stop reading a response
that is larger than the cap. No network is used here: hosts are literal IP
addresses and the HTTP layer is a stub.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("excerpt_agent", _ROOT / "excerpt_agent.py")
ea = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ea)  # importable even without requests/pdfplumber installed


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:11434/api/tags",  # the local Ollama port
        "http://localhost.invalid.:80/",  # does not resolve, no proxy
        "http://169.254.169.254/latest/meta-data/",  # cloud metadata service
        "http://10.0.0.5/internal.pdf",
        "http://192.168.1.10/a.pdf",
        "http://[::1]/a.pdf",
        "http://[fd00::1]/a.pdf",
        "http://0.0.0.0/a.pdf",
        "file:///etc/passwd",
        "ftp://93.184.216.34/a.pdf",
        "gopher://93.184.216.34/",
        "https://user:secret@93.184.216.34/a.pdf",
        "https:///nohost.pdf",
        "javascript:alert(1)",
        "",
        None,
    ],
)
def test_non_public_or_non_http_urls_are_refused(url, monkeypatch):
    for var in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        monkeypatch.delenv(var, raising=False)
    assert ea.is_public_http_url(url) is False


@pytest.mark.parametrize("url", ["https://93.184.216.34/a.pdf", "http://93.184.216.34:8080/a.pdf"])
def test_public_addresses_are_allowed(url):
    assert ea.is_public_http_url(url) is True


class _Response:
    def __init__(self, status=200, headers=None, chunks=()):
        self.status_code, self.headers, self._chunks, self.closed = (
            status,
            headers or {},
            chunks,
            False,
        )

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def iter_content(self, chunk_size=65536):
        yield from self._chunks

    def close(self):
        self.closed = True


class _Requests:
    """Stands in for the `requests` module: replays scripted responses."""

    def __init__(self, responses):
        self.responses, self.requested = list(responses), []

    def Session(self):  # noqa: N802 - mirrors requests.Session
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get(self, url, **kwargs):
        assert kwargs.get("allow_redirects") is False, "redirects must be followed by hand"
        assert kwargs.get("stream") is True
        self.requested.append(url)
        return self.responses.pop(0)


def test_fetch_returns_the_body(monkeypatch):
    stub = _Requests([_Response(chunks=[b"%PDF-", b"1.7 body"])])
    monkeypatch.setattr(ea, "requests", stub)
    assert ea.fetch_bytes("https://93.184.216.34/a.pdf") == b"%PDF-1.7 body"


def test_fetch_refuses_a_private_address_without_any_request(monkeypatch):
    stub = _Requests([])
    monkeypatch.setattr(ea, "requests", stub)
    with pytest.raises(ValueError, match="not a public"):
        ea.fetch_bytes("http://169.254.169.254/latest/meta-data/")
    assert stub.requested == []


def test_redirect_to_a_private_address_is_refused(monkeypatch):
    """A public link that bounces to an internal host is the classic bypass."""
    hop = _Response(status=302, headers={"Location": "http://127.0.0.1:11434/api/tags"})
    stub = _Requests([hop])
    monkeypatch.setattr(ea, "requests", stub)
    with pytest.raises(ValueError, match="not a public"):
        ea.fetch_bytes("https://93.184.216.34/a.pdf")
    assert stub.requested == ["https://93.184.216.34/a.pdf"]  # the second hop was never requested
    assert hop.closed


def test_relative_redirects_are_followed_and_bounded(monkeypatch):
    stub = _Requests(
        [_Response(status=301, headers={"Location": "/final.pdf"}), _Response(chunks=[b"ok"])]
    )
    monkeypatch.setattr(ea, "requests", stub)
    assert ea.fetch_bytes("https://93.184.216.34/a.pdf") == b"ok"
    assert stub.requested[-1] == "https://93.184.216.34/final.pdf"

    loop = [_Response(status=302, headers={"Location": "/again"}) for _ in range(20)]
    monkeypatch.setattr(ea, "requests", _Requests(loop))
    with pytest.raises(ValueError, match="too many redirects"):
        ea.fetch_bytes("https://93.184.216.34/a.pdf")


def test_oversized_download_is_cut_off(monkeypatch):
    response = _Response(chunks=[b"x" * 600, b"x" * 600, b"x" * 600])
    monkeypatch.setattr(ea, "requests", _Requests([response]))
    with pytest.raises(ValueError, match="exceeds"):
        ea.fetch_bytes("https://93.184.216.34/big.pdf", max_bytes=1000)
    assert response.closed
