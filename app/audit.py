"""Append to the GDPR-mandated audit log (PRD §6 / persona Kai)."""
from __future__ import annotations

import json
import uuid
from typing import Any

from app.db.pool import get_pool


async def write(
    *,
    tenant_id: str | None,
    actor_sub: str | None,
    action: str,
    target_type: str | None = None,
    target_id: str | None = None,
    details: dict[str, Any] | None = None,
    request_id: str | None = None,
) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO audit_log (tenant_id, actor_sub, action, target_type, target_id, details, request_id)
            VALUES ($1, $2, $3, $4, $5, $6::jsonb, $7)
            """,
            uuid.UUID(tenant_id) if tenant_id else None,
            actor_sub,
            action,
            target_type,
            target_id,
            json.dumps(details or {}),
            uuid.UUID(request_id) if request_id else None,
        )
