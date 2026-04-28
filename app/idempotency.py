"""Idempotency-Key helper, per PRD §7."""
from __future__ import annotations

import hashlib
import json
from typing import Any

from app.db.pool import get_pool


def hash_request(method: str, path: str, body: Any) -> str:
    raw = f"{method}:{path}:{json.dumps(body, sort_keys=True, default=str)}".encode()
    return hashlib.sha256(raw).hexdigest()


async def get_cached(client_id: str, key: str) -> tuple[int, dict] | None:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT request_hash, response, status_code
              FROM idempotency_keys
             WHERE client_id = $1 AND key = $2
            """,
            client_id,
            key,
        )
    if row is None:
        return None
    return int(row["status_code"]), {
        "request_hash": row["request_hash"],
        "response": row["response"],
    }


async def store(
    client_id: str, key: str, request_hash: str, status_code: int, response: dict
) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO idempotency_keys (client_id, key, request_hash, response, status_code)
            VALUES ($1, $2, $3, $4::jsonb, $5)
            ON CONFLICT (client_id, key) DO NOTHING
            """,
            client_id,
            key,
            request_hash,
            json.dumps(response),
            status_code,
        )
