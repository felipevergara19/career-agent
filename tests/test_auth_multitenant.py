"""Tests for Cloudflare Access JWT auth, multi-tenant isolation, and security headers."""

from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.auth import derive_tenant_id, resolve_tenant_root, validate_tenant_id
from app.main import app

client = TestClient(app)


def test_security_headers_present():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert "max-age=31536000" in resp.headers.get("Strict-Transport-Security", "")
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"


def test_me_endpoint_local_fallback():
    resp = client.get("/api/me")
    assert resp.status_code == 200
    data = resp.json()
    assert data["tenant_id"] == "default"
    assert data["logout_url"] == "/cdn-cgi/access/logout"


def test_cloudflare_access_rejects_missing_jwt(monkeypatch):
    monkeypatch.setenv("CF_ACCESS_AUD", "test-aud-123")
    monkeypatch.setenv("CF_ACCESS_TEAM_DOMAIN", "dess.cloudflareaccess.com")
    resp = client.get("/api/me")
    assert resp.status_code == 401
    assert "Missing Cloudflare Access JWT" in resp.json()["detail"]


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
