"""User CRUD + GDPR purge (PRD §5, §6, persona Kai)."""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr, Field

from app import audit
from app.db.pool import get_pool
from app.jobs.runner import enqueue_job
from app.security import require_tenant

router = APIRouter(prefix="/v1/users", tags=["users"])


def _h(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=200)
    password: str = Field(..., min_length=4, max_length=200)


class UserOut(BaseModel):
    id: str
    tenant_id: str
    email: str
    name: str
    created_at: str
    pii_purged_at: str | None = None
    deleted_at: str | None = None


class PurgeAccepted(BaseModel):
    job_id: str
    status: str


def _row_to_user(row: dict) -> UserOut:
    return UserOut(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        email=row["email"],
        name=row["name"],
        created_at=row["created_at"].isoformat(),
        pii_purged_at=row["pii_purged_at"].isoformat() if row["pii_purged_at"] else None,
        deleted_at=row["deleted_at"].isoformat() if row["deleted_at"] else None,
    )


@router.get("", summary="List users in caller's tenant")
async def list_users(
    auth=Depends(require_tenant),
    cursor: str | None = None,
    limit: int = 50,
) -> dict[str, Any]:
    _, tenant_id = auth
    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail={"code": "BAD_REQUEST", "message": "limit must be between 1 and 500"},
        )
    pool = get_pool()
    async with pool.acquire() as conn:
        if cursor:
            try:
                cursor_id = uuid.UUID(cursor)
            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail={"code": "BAD_REQUEST", "message": "Invalid cursor"},
                ) from exc
            rows = await conn.fetch(
                "SELECT * FROM users WHERE tenant_id = $1 AND id > $2"
                " ORDER BY id ASC LIMIT $3",
                uuid.UUID(tenant_id),
                cursor_id,
                limit,
            )
        else:
            rows = await conn.fetch(
                "SELECT * FROM users WHERE tenant_id = $1 ORDER BY id ASC LIMIT $2",
                uuid.UUID(tenant_id),
                limit,
            )
    items = [_row_to_user(dict(r)) for r in rows]
    next_cursor = items[-1].id if len(items) == limit else None
    return {"items": [i.model_dump() for i in items], "next_cursor": next_cursor}


@router.post("", response_model=UserOut, status_code=201, summary="Create a user")
async def create_user(
    body: UserCreate,
    request: Request,
    auth=Depends(require_tenant),
) -> UserOut:
    claims, tenant_id = auth
    pool = get_pool()
    async with pool.acquire() as conn:
        try:
            row = await conn.fetchrow(
                """
                INSERT INTO users (tenant_id, email, name, password_hash)
                VALUES ($1, $2, $3, $4)
                RETURNING *
                """,
                uuid.UUID(tenant_id),
                body.email,
                body.name,
                _h(body.password),
            )
        except Exception as exc:
            raise HTTPException(
                status_code=409,
                detail={"code": "CONFLICT", "message": "User already exists"},
            ) from exc
    await audit.write(
        tenant_id=tenant_id,
        actor_sub=claims.get("sub"),
        action="user.create",
        target_type="user",
        target_id=str(row["id"]),
        request_id=getattr(request.state, "request_id", None),
    )
    return _row_to_user(dict(row))


@router.get("/{user_id}", response_model=UserOut, summary="Get a user (Maya P0)")
async def get_user(user_id: str, auth=Depends(require_tenant)) -> UserOut:
    _, tenant_id = auth
    try:
        uid = uuid.UUID(user_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=400, detail={"code": "BAD_REQUEST", "message": "Invalid user id"}
        ) from exc
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM users WHERE id = $1 AND tenant_id = $2 AND deleted_at IS NULL",
            uid,
            uuid.UUID(tenant_id),
        )
    if not row:
        raise HTTPException(
            status_code=404, detail={"code": "NOT_FOUND", "message": "User not found"}
        )
    return _row_to_user(dict(row))


@router.delete(
    "/{user_id}/pii",
    response_model=PurgeAccepted,
    status_code=202,
    summary="GDPR right-to-erasure: enqueue PII purge job (Kai P1)",
)
async def purge_user_pii(
    user_id: str, request: Request, auth=Depends(require_tenant)
) -> PurgeAccepted:
    claims, tenant_id = auth
    try:
        uid = uuid.UUID(user_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=400, detail={"code": "BAD_REQUEST", "message": "Invalid user id"}
        ) from exc
    pool = get_pool()
    async with pool.acquire() as conn:
        exists = await conn.fetchval(
            "SELECT 1 FROM users WHERE id = $1 AND tenant_id = $2", uid, uuid.UUID(tenant_id)
        )
    if not exists:
        raise HTTPException(
            status_code=404, detail={"code": "NOT_FOUND", "message": "User not found"}
        )
    job_id = await enqueue_job(
        tenant_id=tenant_id, job_type="gdpr_purge", payload={"user_id": str(uid)}
    )
    await audit.write(
        tenant_id=tenant_id,
        actor_sub=claims.get("sub"),
        action="user.pii_purge_requested",
        target_type="user",
        target_id=str(uid),
        details={"job_id": job_id},
        request_id=getattr(request.state, "request_id", None),
    )
    return PurgeAccepted(job_id=job_id, status="queued")
