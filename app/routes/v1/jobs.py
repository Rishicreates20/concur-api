"""Job status (PRD §6.2)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.db.pool import get_pool
from app.security import require_tenant

router = APIRouter(prefix="/v1/jobs", tags=["jobs"])


@router.get("/{job_id}", summary="Get job status")
async def get_job(job_id: str, auth=Depends(require_tenant)) -> dict:
    _, tenant_id = auth
    try:
        jid = uuid.UUID(job_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=400, detail={"code": "BAD_REQUEST", "message": "Invalid job id"}
        ) from exc
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, job_type, status, result, error, created_at, updated_at"
            " FROM jobs WHERE id = $1 AND tenant_id = $2",
            jid,
            uuid.UUID(tenant_id),
        )
    if not row:
        raise HTTPException(
            status_code=404, detail={"code": "NOT_FOUND", "message": "Job not found"}
        )
    return {
        "id": str(row["id"]),
        "job_type": row["job_type"],
        "status": row["status"],
        "result": row["result"],
        "error": row["error"],
        "created_at": row["created_at"].isoformat(),
        "updated_at": row["updated_at"].isoformat(),
    }
