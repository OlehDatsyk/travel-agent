"""Shared, lazily-instantiated async HTTP client for infrastructure adapters.

A single module-level ``httpx.AsyncClient`` is reused across requests for
connection pooling efficiency, and is closed on application shutdown via
:func:`close_http_client` (wired up in ``app.main``).
"""

from __future__ import annotations

import httpx

_client: httpx.AsyncClient | None = None

_DEFAULT_TIMEOUT = httpx.Timeout(10.0, connect=5.0)
_DEFAULT_HEADERS = {"User-Agent": "travel-agent/1.0 (educational demo project)"}


def get_http_client() -> httpx.AsyncClient:
    """Return the shared HTTP client, creating it on first use."""
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(timeout=_DEFAULT_TIMEOUT, headers=_DEFAULT_HEADERS)
    return _client


async def close_http_client() -> None:
    """Close the shared HTTP client. Call once on application shutdown."""
    global _client
    if _client is not None and not _client.is_closed:
        await _client.aclose()
    _client = None
