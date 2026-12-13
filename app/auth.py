"""Cloudflare Access Zero Trust JWT authentication & multi-tenant context."""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path

import jwt
from fastapi import Depends, HTTPException, Request, status
from jwt import PyJWKClient

_JWKS_CLIENTS: dict[str, PyJWKClient] = {}
_TENANT_ID_RE = re.compile(r"^[a-z0-9_-]{3,32}$")


@dataclass(frozen=True)
class TenantContext:
    """Authenticated tenant identity extracted from Cloudflare Access JWT."""

    tenant_id: str
    email: str
    is_demo: bool = False


def derive_tenant_id(email: str) -> str:
    """Derive a stable, filesystem-safe 16-char tenant ID from a verified email."""
    normalized = email.strip().lower()
    if not normalized:
        return "default"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def validate_tenant_id(tenant_id: str) -> str:
    """Ensure tenant_id cannot be used for path traversal."""
    if not _TENANT_ID_RE.match(tenant_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid tenant identifier",
        )
    return tenant_id


def _get_jwks_client(jwks_url: str) -> PyJWKClient:
    if jwks_url not in _JWKS_CLIENTS:
        _JWKS_CLIENTS[jwks_url] = PyJWKClient(
            jwks_url,
            cache_jwk_set=True,
            lifespan=3600,
            headers={"User-Agent": "CareerAgent/2.1"},
        )
    return _JWKS_CLIENTS[jwks_url]


def verify_cloudflare_jwt(token: str, team_domain: str, audience: str, jwks_url: str | None = None) -> dict:
    """Verify RS256 signature, issuer, expiration, and audience of Cf-Access-Jwt-Assertion."""
    url = jwks_url or os.environ.get("CF_ACCESS_JWKS_URL", "").strip() or f"https://{team_domain}/cdn-cgi/access/certs"
    client = _get_jwks_client(url)
    signing_key = client.get_signing_key_from_jwt(token)
    return jwt.decode(
        token,
        signing_key.key,
        algorithms=["RS256"],
        audience=audience,
        issuer=f"https://{team_domain}",
        options={"require": ["exp", "iat", "aud", "iss"]},
    )


def get_current_tenant(request: Request) -> TenantContext:
    """Resolve authenticated TenantContext from Cloudflare Access or local dev fallback."""
    aud = os.environ.get("CF_ACCESS_AUD", "").strip()
    team_domain = os.environ.get("CF_ACCESS_TEAM_DOMAIN", "").strip()

    if aud and team_domain:
        token = request.headers.get("Cf-Access-Jwt-Assertion", "").strip()
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing Cloudflare Access JWT",
            )
        host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(":")[0].strip()
        jwks_url = os.environ.get("CF_ACCESS_JWKS_URL", "").strip()
        if not jwks_url and host and "." in host and not host.startswith("localhost"):
            jwks_url = f"https://{host}/cdn-cgi/access/certs"
        try:
            claims = verify_cloudflare_jwt(token, team_domain, aud, jwks_url=jwks_url or None)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Cloudflare Access JWT",
            ) from exc

        email = (claims.get("email") or "").strip().lower()
        if not email:
            sub = (claims.get("sub") or "anonymous").strip()
            email = f"{sub}@service.local"

        demo_emails = {
            e.strip().lower()
            for e in os.environ.get("DEMO_EMAILS", "demo@dess.cloud").split(",")
            if e.strip()
        }
        if email in demo_emails:
            ctx = TenantContext(tenant_id="demo", email=email, is_demo=True)
            request.state.tenant_id = ctx.tenant_id
            return ctx

        # Allow primary owner email to map to 'default' for seamless migration of existing data
        owner_email = os.environ.get("PRIMARY_OWNER_EMAIL", "").strip().lower()
        tid = "default" if (owner_email and email == owner_email) else derive_tenant_id(email)
        ctx = TenantContext(tenant_id=validate_tenant_id(tid), email=email, is_demo=False)
        request.state.tenant_id = ctx.tenant_id
        return ctx

    # Local/legacy fallback (only when Cloudflare Access is not configured)
    env = os.environ.get("APP_ENV", "local").lower()
    if env in {"prod", "production", "staging"} and os.environ.get("ALLOW_INSECURE_LOCAL_AUTH", "false").lower() != "true":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication not configured for cloud environment",
        )

    dev_tenant = validate_tenant_id(os.environ.get("LOCAL_TENANT_ID", "default"))
    ctx = TenantContext(tenant_id=dev_tenant, email="local@localhost", is_demo=(dev_tenant == "demo"))
    request.state.tenant_id = ctx.tenant_id
    return ctx


def require_writable_tenant(tenant: TenantContext = Depends(get_current_tenant)) -> TenantContext:
    """Reject mutating operations for read-only demo tenants."""
    if tenant.is_demo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo workspace is read-only",
        )
    return tenant


def resolve_tenant_root(base_data_dir: Path, tenant_id: str) -> Path:
    """Resolve and safely confine tenant data directory under base_data_dir/tenants/<tenant_id>."""
    safe_tid = validate_tenant_id(tenant_id)
    tenants_base = (base_data_dir / "tenants").resolve()
    tenant_root = (tenants_base / safe_tid).resolve()
    if not tenant_root.is_relative_to(tenants_base):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid tenant storage path",
        )
    return tenant_root
