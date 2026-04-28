"""Event ingestion (async) + cursor-paginated read (PRD §6.2, §6.3, persona Omar)."""
from __future__ import annotations

import base64
import json
import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app import idempotency
from app.db.pool import get_pool
from app.jobs.runner import enqueue_job
from app.security import require_tenant

router = APIRouter(prefix="/v1/events", tags=["events"])


class EventCreate(BaseModel):
    event_type: str = Field(..., min_length=1, max_length=100)
    payload: dict[str, Any] = Field(default_factory=dict)


class EventAccepted(BaseModel):
    job_id: str
    status: str


def _encode_cursor(created_at: datetime, eid: int) -> str:
    raw = json.dumps({"t": created_at.isoformat(), "i": eid}).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _decode_cursor(cursor: str) -> tuple[datetime, int]:
    pad = "=" * (-len(cursor) % 4)
    data = json.loads(base64.urlsafe_b64decode(cursor + pad))
    return datetime.fromisoformat(data["t"]), int(data["i"])


@router.post(
    "",
    response_model=EventAccepted,
    status_code=202,
    summary="Ingest event (async, returns 202 + job_id)",
)
async def ingest_event(
    body: EventCreate,
    request: Request,
    response: Response,
    auth=Depends(require_tenant),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> EventAccepted:
    claims, tenant_id = auth
    client_id = claims.get("client_id") or claims.get("sub") or "anonymous"
    payload_dict = body.model_dump()

    if idempotency_key:
        request_hash = idempotency.hash_request("POST", "/v1/events", payload_dict)
        cached = await idempotency.get_cached(client_id, idempotency_key)
        if cached is not None:
            status_code, data = cached
            if data["request_hash"] != request_hash:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "code": "CONFLICT",
                        "message": "Idempotency-Key reused with different body",
                    },
                )
            response.status_code = status_code
            return EventAccepted(**data["response"])

    job_id = await enqueue_job(
        tenant_id=tenant_id, job_type="ingest_event", payload=payload_dict
    )
    out = EventAccepted(job_id=job_id, status="queued")

    if idempotency_key:
        await idempotency.store(
            client_id, idempotency_key, request_hash, 202, out.model_dump()
        )
    return out


@router.get("", summary="List events with cursor pagination")
async def list_events(
    auth=Depends(require_tenant),
    cursor: str | None = None,
    limit: int = 100,
    event_type: str | None = None,
) -> dict[str, Any]:
    _, tenant_id = auth
    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail={"code": "BAD_REQUEST", "message": "limit must be between 1 and 500"},
        )
    pool = get_pool()
    args: list[Any] = [uuid.UUID(tenant_id)]
    where = ["tenant_id = $1"]
    if event_type:
        args.append(event_type)
        where.append(f"event_type = ${len(args)}")
    if cursor:
        try:
            ts, eid = _decode_cursor(cursor)
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail={"code": "BAD_REQUEST", "message": "Invalid cursor"},
            ) from exc
        args.extend([ts, eid])
        where.append(
            f"(created_at, id) < (${len(args)-1}, ${len(args)})"
        )
    args.append(limit)
    sql = (
        "SELECT id, event_type, payload, created_at FROM events"
        f" WHERE {' AND '.join(where)}"
        f" ORDER BY created_at DESC, id DESC LIMIT ${len(args)}"
    )
    async with pool.acquire() as conn:
        rows = await conn.fetch(sql, *args)
    items = [
        {
            "id": r["id"],
            "event_type": r["event_type"],
            "payload": r["payload"],
            "created_at": r["created_at"].isoformat(),
        }
        for r in rows
    ]
    next_cursor = (
        _encode_cursor(rows[-1]["created_at"], rows[-1]["id"])
        if len(rows) == limit
        else None
    )
    return {"items": items, "next_cursor": next_cursor}
