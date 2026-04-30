"""Schema bootstrap. Idempotent — runs on every app startup."""
from __future__ import annotations

import hashlib
import uuid

from app.config import get_settings
from app.db.pool import get_pool

DDL = """
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS tenants (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        TEXT NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    email           TEXT NOT NULL,
    name            TEXT NOT NULL,
    password_hash   TEXT,
    supabase_user_id UUID,
    auth_provider   TEXT NOT NULL DEFAULT 'local',
    deleted_at      TIMESTAMPTZ,
    pii_purged_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, email)
);
CREATE INDEX IF NOT EXISTS idx_users_tenant ON users(tenant_id);
ALTER TABLE users ADD COLUMN IF NOT EXISTS supabase_user_id UUID;
ALTER TABLE users ADD COLUMN IF NOT EXISTS auth_provider TEXT NOT NULL DEFAULT 'local';
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_supabase_user_id
    ON users(supabase_user_id) WHERE supabase_user_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS api_clients (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID REFERENCES tenants(id) ON DELETE CASCADE,
    client_id           TEXT NOT NULL UNIQUE,
    client_secret_hash  TEXT NOT NULL,
    name                TEXT NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS events (
    id          BIGSERIAL PRIMARY KEY,
    tenant_id   UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    event_type  TEXT NOT NULL,
    payload     JSONB NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_events_tenant_created ON events(tenant_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_events_type ON events(tenant_id, event_type);

CREATE TABLE IF NOT EXISTS jobs (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   UUID REFERENCES tenants(id) ON DELETE CASCADE,
    job_type    TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'queued',
    payload     JSONB NOT NULL DEFAULT '{}'::jsonb,
    result      JSONB,
    error       TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_jobs_tenant_created ON jobs(tenant_id, created_at DESC);

CREATE TABLE IF NOT EXISTS idempotency_keys (
    client_id     TEXT NOT NULL,
    key           TEXT NOT NULL,
    request_hash  TEXT NOT NULL,
    response      JSONB NOT NULL,
    status_code   INT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (client_id, key)
);

CREATE TABLE IF NOT EXISTS audit_log (
    id           BIGSERIAL PRIMARY KEY,
    tenant_id    UUID,
    actor_sub    TEXT,
    action       TEXT NOT NULL,
    target_type  TEXT,
    target_id    TEXT,
    details      JSONB NOT NULL DEFAULT '{}'::jsonb,
    request_id   UUID,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_tenant_created ON audit_log(tenant_id, created_at DESC);
"""


def _hash(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


async def bootstrap_schema() -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(DDL)


async def seed_demo() -> None:
    settings = get_settings()
    if not settings.seed_demo_data:
        return
    pool = get_pool()
    async with pool.acquire() as conn:
        async with conn.transaction():
            # Tenant
            tenant_row = await conn.fetchrow(
                """
                INSERT INTO tenants (name) VALUES ($1)
                ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                RETURNING id
                """,
                settings.demo_tenant_name,
            )
            tenant_id = tenant_row["id"]

            # Demo user (sub == username for simplicity in dev stub)
            await conn.execute(
                """
                INSERT INTO users (tenant_id, email, name, password_hash)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (tenant_id, email) DO NOTHING
                """,
                tenant_id,
                f"{settings.demo_username}@example.com",
                "Demo User",
                _hash(settings.demo_password),
            )

            # Demo API client
            await conn.execute(
                """
                INSERT INTO api_clients (tenant_id, client_id, client_secret_hash, name)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (client_id) DO NOTHING
                """,
                tenant_id,
                settings.demo_client_id,
                _hash(settings.demo_client_secret),
                "Demo Integration",
            )

            # A few sample events so the dashboard shows something
            existing = await conn.fetchval(
                "SELECT COUNT(*) FROM events WHERE tenant_id = $1", tenant_id
            )
            if existing == 0:
                import json
                from datetime import datetime, timedelta, timezone

                now = datetime.now(timezone.utc)
                rows = []
                for i in range(120):
                    rows.append(
                        (
                            tenant_id,
                            "page_view" if i % 3 else "signup",
                            json.dumps({"path": "/", "i": i}),
                            now - timedelta(minutes=i * 5),
                        )
                    )
                await conn.executemany(
                    "INSERT INTO events (tenant_id, event_type, payload, created_at)"
                    " VALUES ($1, $2, $3::jsonb, $4)",
                    rows,
                )
