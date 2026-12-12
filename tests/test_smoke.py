"""Smoke tests for Career Agent FastAPI application (run in CI without live DBs)."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "postgres" in data
    assert "neo4j" in data
    assert "ia" in data


def test_dashboard_html():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")


def test_list_ofertas():
    resp = client.get("/api/ofertas")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
