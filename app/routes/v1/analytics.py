"""Analytics aggregation (PRD §6.3, persona Priya)."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.pool import get_pool
from app.security import require_tenant

router = APIRouter(prefix="/v1/analytics", tags=["analytics"])


@router.get(
    "/aggregate",
    summary="Aggregate event counts by hour/day for a window",
)
async def aggregate(
    auth=Depends(require_tenant),
    metric: str = Query("events", pattern="^(events|signups|page_views)$"),
    bucket: str = Query("hour", pattern="^(hour|day)$"),
    from_: datetime | None = Query(None, alias="from"),
    to: datetime | None = Query(None),
) -> dict[str, Any]:
    _, tenant_id = auth
    now = datetime.now(timezone.utc)
    if to is None:
        to = now
    if from_ is None:
        from_ = to - timedelta(days=7)
    if from_ >= to:
        raise HTTPException(
            status_code=400,
            detail={"code": "BAD_REQUEST", "message": "'from' must be before 'to'"},
        )

    pool = get_pool()
    type_filter = ""
    args: list[Any] = [uuid.UUID(tenant_id), from_, to]
    if metric == "signups":
        type_filter = " AND event_type = 'signup'"
    elif metric == "page_views":
        type_filter = " AND event_type = 'page_view'"

    sql = f"""
        SELECT date_trunc($4, created_at) AS bucket, COUNT(*) AS count
          FROM events
         WHERE tenant_id = $1 AND created_at >= $2 AND created_at < $3{type_filter}
         GROUP BY bucket
         ORDER BY bucket ASC
    """
    args.append(bucket)
    async with pool.acquire() as conn:
        rows = await conn.fetch(sql, *args)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM events WHERE tenant_id = $1 AND created_at >= $2"
            f" AND created_at < $3{type_filter}",
            uuid.UUID(tenant_id),
            from_,
            to,
        )

    return {
        "metric": metric,
        "bucket": bucket,
        "from": from_.isoformat(),
        "to": to.isoformat(),
        "total": int(total or 0),
        "data": [
            {"bucket": r["bucket"].isoformat(), "count": int(r["count"])} for r in rows
        ],
    }
