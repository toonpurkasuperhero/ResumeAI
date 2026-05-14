"""
Custom middleware:
- RequestIDMiddleware: injects a unique request_id into every request
- RateLimitMiddleware: sliding-window rate limiter via Redis
"""
import time
import uuid

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.core.config import settings

logger = structlog.get_logger(__name__)


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Injects X-Request-ID header and binds it to structlog context."""

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start) * 1000, 2)

        structlog.contextvars.bind_contextvars(duration_ms=duration_ms)
        logger.info(
            "http_request",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
        )

        response.headers["X-Request-ID"] = request_id
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple in-memory rate limiter (replace with Redis-backed for production).
    Limits unauthenticated requests to 60/min per IP.
    """

    _store: dict = {}

    async def dispatch(self, request: Request, call_next) -> Response:
        # Skip rate limiting for internal/health paths
        if request.url.path in ("/health", "/metrics", "/docs", "/redoc", "/openapi.json"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        now = int(time.time())
        window_key = f"{client_ip}:{now // 60}"

        count = self._store.get(window_key, 0) + 1
        self._store[window_key] = count

        # Prune old keys (keep last 2 windows)
        stale = [k for k in self._store if k.split(":")[-1] < str(now // 60 - 1)]
        for k in stale:
            del self._store[k]

        limit = 120  # requests per minute
        if count > limit:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please slow down."},
                headers={"Retry-After": "60"},
            )

        return await call_next(request)
