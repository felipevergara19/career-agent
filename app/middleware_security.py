"""Security headers and structured JSON audit logging middleware (SOC 2 / ISO 27001)."""

from __future__ import annotations

import json
import logging
import time

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

audit_logger = logging.getLogger("career_agent.audit")
if not audit_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    audit_logger.addHandler(handler)
    audit_logger.setLevel(logging.INFO)


class SecurityAndAuditMiddleware(BaseHTTPMiddleware):
    """Attach HTTP security headers and emit structured audit logs per request."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.monotonic()
        response: Response = await call_next(request)
        duration_ms = round((time.monotonic() - start) * 1000, 2)

        # Standard security headers (allow same-origin iframe preview ONLY for /api/files/ PDF viewer)
        is_file_preview = request.url.path.startswith("/api/files/")
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN" if is_file_preview else "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        frame_ancestors = "'self'" if is_file_preview else "'none'"
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; "
            f"style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-src 'self'; frame-ancestors {frame_ancestors};",
        )

        if request.url.path.startswith("/api/"):
            tenant_id = getattr(request.state, "tenant_id", "anonymous")
            audit_logger.info(
                json.dumps(
                    {
                        "event": "api_access",
                        "method": request.method,
                        "path": request.url.path,
                        "status_code": response.status_code,
                        "tenant_id": tenant_id,
                        "duration_ms": duration_ms,
                    }
                )
            )

        return response
