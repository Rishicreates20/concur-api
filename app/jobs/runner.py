"""In-process async job runner.

Persists job state to Postgres so /v1/jobs/{id} reflects it. PRD §6.2 calls
for ARQ on Valkey; this is a Replit-friendly substitute with the same
externally-observable behaviour.
"""
from __future__ import annotations

import asyncio
import json
import logging
import uuid
from typing import Any

from app.db.pool import get_pool

logger = logging.getLogger("concurserve.jobs")


async def enqueue_job(
    *, tenant_id: str, job_type: str, payload: dict[str, Any]
) -> str:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO jobs (tenant_id, job_type, status, payload)
            VALUES ($1, $2, 'queued', $3::jsonb)
            RETURNING id
            """,
            uuid.UUID(tenant_id),
            job_type,
            json.dumps(payload),
        )
    job_id = str(row["id"])
    asyncio.create_task(_run_job(job_id, tenant_id, job_type, payload))
    return job_id


async def _set_status(
    job_id: str,
    status: str,
    *,
    result: Any | None = None,
    error: str | None = None,
) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE jobs
               SET status = $2,
                   result = $3::jsonb,
                   error = $4,
                   updated_at = NOW()
             WHERE id = $1
            """,
            uuid.UUID(job_id),
            status,
            json.dumps(result) if result is not None else None,
            error,
        )


async def _run_job(
    job_id: str, tenant_id: str, job_type: str, payload: dict[str, Any]
) -> None:
    try:
        await _set_status(job_id, "running")
        if job_type == "ingest_event":
            await _job_ingest_event(tenant_id, payload)
            await _set_status(job_id, "done", result={"ok": True})
        elif job_type == "gdpr_purge":
            await _job_gdpr_purge(tenant_id, payload)
            await _set_status(
                job_id, "done", result={"purged_user_id": payload.get("user_id")}
            )
        else:
            await _set_status(job_id, "failed", error=f"Unknown job_type: {job_type}")
    except Exception as exc:  # pragma: no cover - safety net
        logger.exception("Job %s failed", job_id)
        await _set_status(job_id, "failed", error=str(exc))


async def _job_ingest_event(tenant_id: str, payload: dict[str, Any]) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO events (tenant_id, event_type, payload)
            VALUES ($1, $2, $3::jsonb)
            """,
            uuid.UUID(tenant_id),
            payload.get("event_type", "unknown"),
            json.dumps(payload.get("payload", {})),
        )


async def _job_gdpr_purge(tenant_id: str, payload: dict[str, Any]) -> None:
    """PII purge per PRD §6 / persona Kai: nullify PII fields, mark purged."""
    user_id = payload.get("user_id")
    if not user_id:
        raise ValueError("user_id required")
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE users
               SET email = 'redacted-' || id::text || '@purged.local',
                   name = 'REDACTED',
                   password_hash = NULL,
                   pii_purged_at = NOW(),
                   deleted_at = COALESCE(deleted_at, NOW())
             WHERE id = $1 AND tenant_id = $2
            """,
            uuid.UUID(user_id),
            uuid.UUID(tenant_id),
        )
