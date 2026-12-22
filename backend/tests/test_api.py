"""FastAPI root, health, and readiness endpoint tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import create_app


def _make_client_without_db() -> TestClient:
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(_env_file=None)  # type: ignore[call-arg]
    return TestClient(app)


def test_root_endpoint() -> None:
    client = _make_client_without_db()
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "running"
    assert "WorkPlus AI" in body["message"]


def test_health_endpoints() -> None:
    client = _make_client_without_db()

    legacy = client.get("/health")
    assert legacy.status_code == 200
    assert legacy.json()["status"] == "healthy"

    v1 = client.get("/api/v1/health")
    assert v1.status_code == 200
    assert v1.json()["status"] == "healthy"


def test_readiness_returns_503_safely_when_db_unconfigured() -> None:
    client = _make_client_without_db()
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database_configured"] is False
    assert body["database_reachable"] is False
    assert "password" not in str(body).lower()
