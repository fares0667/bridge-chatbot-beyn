import pytest
from fastapi.testclient import TestClient

from backend import main
from backend.analytics.client import BridgeAnalyticsClient
from backend.rag.config import settings
from backend.router.intent import Intent


@pytest.mark.asyncio
async def test_analytics_fail_closed_when_live_url_without_jwt(monkeypatch):
    monkeypatch.setattr(settings, "bridge_api_base_url", "https://api.example.dz")
    monkeypatch.setattr(settings, "allow_mock_analytics", True)
    client = BridgeAnalyticsClient()
    res = await client.fetch(Intent.ANALYTICS_BALANCE, user_jwt=None)
    assert res["status"] == "auth_required"
    assert res["mocked"] is False


def test_health_and_tenant_allowlist():
    client = TestClient(main.app)
    h = client.get("/health")
    assert h.status_code == 200
    body = h.json()
    assert body["status"] == "ok"
    assert body["hybrid_search"] is True
    assert body["embedding_model"] == "alger-ia/dziribert"

    bad = client.post("/rag/ask", json={"query": "Bonjour", "tenant_id": "UNKNOWN_BANK"})
    assert bad.status_code == 403


def test_ask_validation_and_deterministic_routes():
    client = TestClient(main.app)
    empty = client.post("/rag/ask", json={"query": "", "tenant_id": "BRIDGE"})
    assert empty.status_code == 422

    greet = client.post("/rag/ask", json={"query": "Bonjour !", "tenant_id": "BRIDGE"})
    assert greet.status_code == 200
    assert greet.json()["intent"] == "greeting"

    refused = client.post(
        "/rag/ask",
        json={"query": "Fais un virement vers 00100123000012345678", "tenant_id": "BRIDGE"},
    )
    assert refused.status_code == 200
    data = refused.json()
    assert data["intent"] == "action_refused_write"
    assert data["pii_masked"] is True
    assert "rib" in data["pii_types"]
    assert data["action_cta"]["route"] == "/transfers"


def test_ask_stream_sse_events():
    client = TestClient(main.app)
    with client.stream(
        "POST",
        "/rag/ask/stream",
        json={"query": "Bonjour", "tenant_id": "BRIDGE"},
    ) as resp:
        assert resp.status_code == 200
        text = "".join(resp.iter_text())
        assert "event: meta" in text
        assert "event: token" in text
        assert "event: done" in text


def test_delete_session_respects_token_guard(monkeypatch):
    monkeypatch.setattr(settings, "session_delete_token", "top-secret")
    client = TestClient(main.app)
    denied = client.delete("/rag/session/abc123?tenant_id=BRIDGE")
    assert denied.status_code == 401
    allowed = client.delete(
        "/rag/session/abc123?tenant_id=BRIDGE",
        headers={"X-Session-Token": "top-secret"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["status"] == "cleared"
