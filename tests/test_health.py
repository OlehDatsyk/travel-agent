"""Tests for the /health endpoint."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200

    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["app_name"]
    assert "version" in payload
    assert "openai_configured" in payload


def test_chat_without_api_key_returns_503(client: TestClient) -> None:
    """Without OPENAI_API_KEY configured, the chat endpoint should fail clearly."""
    response = client.post("/api/v1/agent/chat", json={"message": "Hello"})
    assert response.status_code == 503
    assert "OPENAI_API_KEY" in response.json()["detail"]
