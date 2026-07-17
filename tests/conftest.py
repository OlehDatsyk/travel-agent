"""Shared pytest fixtures.

Sets safe default environment variables before any application module is
imported, so the test suite never depends on a real ``.env`` file or a real
OpenAI API key.
"""

from __future__ import annotations

import os

os.environ.setdefault("OPENAI_API_KEY", "")
os.environ.setdefault("APP_ENV", "testing")
os.environ.setdefault("LOG_LEVEL", "WARNING")

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def client() -> TestClient:
    """A TestClient wrapping a freshly-constructed FastAPI app."""
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
