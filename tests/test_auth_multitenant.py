"""Tests for Cloudflare Access JWT auth, multi-tenant isolation, demo read-only, and CSP headers."""

from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.auth import derive_tenant_id, resolve_tenant_root, validate_tenant_id
from app.main import app

client = TestClient(app)


def test_security_headers_and_csp_present():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert "max-age=31536000" in resp.headers.get("Strict-Transport-Security", "")
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    csp = resp.headers.get("Content-Security-Policy", "")
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp


def test_files_endpoint_allows_sameorigin_pdf_embed():
    resp = client.get("/api/files/cvs-generados/no-existe.pdf")
    assert resp.status_code == 404
    assert resp.headers.get("X-Frame-Options") == "SAMEORIGIN"
    csp = resp.headers.get("Content-Security-Policy", "")
    assert "frame-ancestors 'self'" in csp


def test_me_endpoint_local_fallback():
    resp = client.get("/api/me")
    assert resp.status_code == 200
    data = resp.json()
    assert data["tenant_id"] == "default"
    assert data["logout_url"] == "/cdn-cgi/access/logout"


@pytest.mark.parametrize(
    "method,path",
    [
        ("GET", "/api/me"),
        ("GET", "/api/ofertas"),
        ("GET", "/api/perfil"),
        ("GET", "/api/grafo/stats"),
        ("GET", "/api/config/ia"),
        ("GET", "/api/pipeline/status"),
        ("GET", "/api/fuentes"),
        ("GET", "/api/analytics"),
        ("GET", "/api/espejo/contexto"),
        ("GET", "/api/espejo/sesiones"),
        ("POST", "/api/sync"),
        ("POST", "/api/estado/reparar"),
    ],
)
def test_cloudflare_access_rejects_missing_jwt_across_endpoints(monkeypatch, method, path):
    monkeypatch.setenv("CF_ACCESS_AUD", "test-aud-123")
    monkeypatch.setenv("CF_ACCESS_TEAM_DOMAIN", "felipelab.cloudflareaccess.com")
    resp = client.request(method, path)
    assert resp.status_code == 401
    assert "Missing Cloudflare Access JWT" in resp.json()["detail"]


def test_demo_tenant_is_read_only(monkeypatch):
    monkeypatch.delenv("CF_ACCESS_AUD", raising=False)
    monkeypatch.setenv("LOCAL_TENANT_ID", "demo")
    resp_get = client.get("/api/me")
    assert resp_get.status_code == 200
    assert resp_get.json()["is_demo"] is True

    resp_post = client.post("/api/sync")
    assert resp_post.status_code == 403
    assert "read-only" in resp_post.json()["detail"]


def test_tenant_id_derivation_and_path_traversal_protection(tmp_path: Path):
    tid_a = derive_tenant_id("Alice@Example.com")
    tid_b = derive_tenant_id("bob@example.com")
    assert tid_a == derive_tenant_id("alice@example.com")
    assert tid_a != tid_b
    assert len(tid_a) == 16

    root_a = resolve_tenant_root(tmp_path, tid_a)
    root_b = resolve_tenant_root(tmp_path, tid_b)
    assert root_a != root_b
    assert root_a.parent == (tmp_path / "tenants").resolve()

    with pytest.raises(HTTPException):
        validate_tenant_id("../etc/passwd")
