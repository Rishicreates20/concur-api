"""Standard error envelope: { code, message, details?, request_id } per PRD §7."""
from __future__ import annotations

import logging
import uuid
from typing import Any

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("concurserve.errors")


_HTTP_CODE_MAP: dict[int, str] = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    409: "CONFLICT",
    422: "UNPROCESSABLE_ENTITY",
    429: "TOO_MANY_REQUESTS",
    500: "INTERNAL_ERROR",
    503: "SERVICE_UNAVAILABLE",
}


def _request_id(request: Request) -> str:
    return getattr(request.state, "request_id", None) or str(uuid.uuid4())


def envelope(
    *,
    code: str,
    message: str,
    request_id: str,
    details: Any | None = None,
    status_code: int = 400,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body: dict[str, Any] = {"code": code, "message": message, "request_id": request_id}
    if details is not None:
        body["details"] = details
    return JSONResponse(status_code=status_code, content=body, headers=headers or {})


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    code = _HTTP_CODE_MAP.get(exc.status_code, "ERROR")
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        code = exc.detail.get("code", code)
        message = exc.detail.get("message", "")
        details = exc.detail.get("details")
    else:
        message = str(exc.detail) if exc.detail is not None else code
        details = None
    return envelope(
        code=code,
        message=message,
        request_id=_request_id(request),
        details=details,
        status_code=exc.status_code,
        headers=getattr(exc, "headers", None),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return envelope(
        code="VALIDATION_ERROR",
        message="Request validation failed",
        request_id=_request_id(request),
        details=exc.errors(),
        status_code=422,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception", exc_info=exc)
    return envelope(
        code="INTERNAL_ERROR",
        message="An unexpected error occurred",
        request_id=_request_id(request),
        status_code=500,
    )
