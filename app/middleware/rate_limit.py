"""Sliding-window rate limiter per PRD §6.4.

Implements per-client and per-tenant limits. In production this should run on
Valkey/Redis with the same sliding window semantics; here it's in-process,
which is fine for a single-pod dev/MVP deployment on Replit.
"""
from __future__ import annotations

import asyncio
import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.config import get_settings
from app.middleware.error_envelope import envelope


class SlidingWindow:
    def __init__(self, limit: int, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def hit(self, key: str) -> tuple[bool, int, float]:
        """Returns (allowed, remaining, retry_after_seconds)."""
        now = time.monotonic()
        async with self._lock:
            q = self._buckets[key]
            # Drop entries outside the window
            cutoff = now - self.window
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.limit:
                oldest = q[0]
                retry_after = max(1.0, self.window - (now - oldest))
                return False, 0, retry_after
            q.append(now)
            return True, max(0, self.limit - len(q)), 0.0


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Applies per-client and per-tenant sliding-window limits.

    The client key prefers `X-Client-Id` header (set by integrators), falling
    back to client IP. The tenant key prefers `X-Tenant-Id` header or the JWT
    `tenant_id` claim (resolved upstream); falls back to anonymous.

    Skips rate-limiting for /healthz, /readyz, /docs, /openapi.json, and JWKS.
    """

    SKIP_PREFIXES = ("/healthz", "/readyz", "/docs", "/redoc", "/openapi.json", "/.well-known")

    def __init__(self, app) -> None:  # type: ignore[no-untyped-def]
        super().__init__(app)
        s = get_settings()
        self._client_window = SlidingWindow(s.rate_limit_per_client_per_minute)
        self._tenant_window = SlidingWindow(s.rate_limit_per_tenant_per_minute)

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        if any(path.startswith(p) for p in self.SKIP_PREFIXES) or path == "/":
            return await call_next(request)

        client_key = request.headers.get("x-client-id") or (
            request.client.host if request.client else "anonymous"
        )
        tenant_key = request.headers.get("x-tenant-id") or "anonymous"

        c_ok, c_remaining, c_retry = await self._client_window.hit(f"client:{client_key}")
        t_ok, t_remaining, t_retry = await self._tenant_window.hit(f"tenant:{tenant_key}")

        if not c_ok or not t_ok:
            scope = "client" if not c_ok else "tenant"
            limit = (
                self._client_window.limit if not c_ok else self._tenant_window.limit
            )
            retry_after = int(c_retry if not c_ok else t_retry) + 1
            request_id = getattr(request.state, "request_id", "")
            return envelope(
                code="TOO_MANY_REQUESTS",
                message=f"{scope} rate limit exceeded",
                request_id=request_id,
                status_code=429,
                headers={
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Scope": scope,
                    "Retry-After": str(retry_after),
                },
            )

        response = await call_next(request)
        # Always advertise client headers
        response.headers["X-RateLimit-Limit"] = str(self._client_window.limit)
        response.headers["X-RateLimit-Remaining"] = str(c_remaining)
        return response
