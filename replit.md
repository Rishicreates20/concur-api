# ConcurServe API

JWT-secured, async-first API platform built per PRD v1.0 — serves mobile apps,
third-party integrators, internal analytics pipelines, and SSO consumers
concurrently. Targets sub-200ms P95 reads at 1,000 RPS, 99.9% SLA.

This repository contains both the **FastAPI backend** (`app/`) and a **Next.js 15
frontend** (`web/`) that exercises the API and ships the design system from the
design doc.

---

## Workflows

| Workflow | Command | Port | Output |
|---|---|---|---|
| `Start application` | `cd web && npm run dev` | 5000 | webview (the user's preview) |
| `Backend API` | `uvicorn app.main:app --host 0.0.0.0 --port 8000` | 8000 | console |

The frontend talks to the backend through Next.js route handlers
(`/api/auth/login`, `/api/auth/logout`, `/api/proxy/[...path]`). JWTs are kept
in `httpOnly` cookies (`cs_access`, `cs_refresh`) and never exposed to the
browser.

## Demo credentials (auto-seeded on first boot)

- **Password grant** — `demo` / `demo` (tenant *Acme Corp*)
- **Client-credentials grant** — `demo-client` / `demo-secret`

The bootstrap creates the tenant, user, client, and ~120 synthetic events so
the dashboard has data to show.

---

## Backend (`app/`)

- **Stack**: Python 3.12 · FastAPI · asyncpg · pyjwt[crypto] · pydantic v2
- **DB**: Replit Postgres (`DATABASE_URL`) — schema bootstrapped on startup
- **JWT**: RS256, kid `concurserve-key-1`. Keys auto-generated to `.keys/`
  (gitignored). Access TTL 15 min; refresh 7 days. JWKS published at
  `/.well-known/jwks.json`.

### Endpoints (P0)

```
GET  /                                 service banner
GET  /healthz                          liveness
GET  /readyz                           readiness (incl. DB ping)
GET  /.well-known/jwks.json            public JWKS (RS256)

POST /auth/token                       password OR client_credentials grant
POST /auth/refresh                     rotate access + refresh tokens
GET  /auth/me                          inspect current claims

GET    /v1/users                       list users (cursor paginated)
POST   /v1/users                       create user
GET    /v1/users/{id}                  fetch one
DELETE /v1/users/{id}/pii              GDPR right-to-erasure (202 + job_id)

POST /v1/events                        async ingest (202 + job_id, Idempotency-Key)
GET  /v1/events                        cursor-paginated list (?event_type=)
GET  /v1/jobs/{id}                     job status: queued|running|done|failed

GET  /v1/analytics/aggregate           bucketed aggregation (hour|day)
```

### Cross-cutting

- **Error envelope** — every non-2xx response: `{code, message, request_id, details?}`
- **Rate limit** — sliding window, per-client 1000/min + per-tenant 5000/min;
  emits `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After`
- **Idempotency** — `Idempotency-Key` header on `POST /v1/events`, cached 24h
- **Audit log** — every mutation persisted with `request_id` for correlation
- **Async jobs** — in-process worker (Replit-friendly substitute for ARQ/Valkey)

### Tables

`tenants`, `users`, `api_clients`, `events`, `jobs`, `idempotency_keys`,
`audit_log` — all carrying `tenant_id` for multi-tenant isolation.

---

## Frontend (`web/`)

- **Stack**: Next.js 15.0.3 (App Router) · React 19 RC · TypeScript ·
  Tailwind v4 (beta) · Recharts · lucide-react
- **Fonts**: Sora (display), DM Sans (body), JetBrains Mono (code) — wired via
  `next/font/google`
- **Design tokens**: full palette, typography, components from the design doc
  live in `web/app/globals.css` (`btn`, `card`, `badge`, `input`, `nav-item`,
  `code-block`, `dtable`, ambient blobs)

### Pages

- `/` — landing with hero, feature grid, CTAs
- `/login` — password grant form, sets httpOnly cookies
- `/dashboard` — gated server component: metric cards, throughput chart,
  recent events table, "emit event" widget that fires a 202 job
- `/dashboard/events` — cursor-paginated event log
- `/docs` — endpoint reference + quickstart + error envelope

### Server-side BFF

- `web/lib/api.ts` — `backendFetch()`/`backendJSON()` server helpers that read
  `cs_access` from cookies and inject the Bearer header
- `web/app/api/auth/login/route.ts` — POST → backend `/auth/token` → set cookies
- `web/app/api/auth/logout/route.ts` — clears cookies
- `web/app/api/proxy/[...path]/route.ts` — catch-all server proxy for
  authenticated browser-side calls

---

## Replit substitutions vs. PRD

| PRD calls for | Replit substitute |
|---|---|
| Postgres + MongoDB | Replit Postgres (events stored in JSONB) |
| ARQ + Valkey/Redis queue | In-process asyncio worker + Postgres `jobs` table |
| Keycloak (OIDC) | Self-issued RS256 JWTs with public JWKS |
| Redis-backed rate limit | Postgres sliding-window counters |

All public surfaces (endpoints, headers, error envelope, JWT format) match the
PRD so a real Keycloak/Valkey/MongoDB swap is a drop-in for production.

---

## User preferences

- "Both" path: backend AND frontend.
- Use Replit-native infra; avoid external services.
- Match the design doc visuals (dark theme, ambient blobs, Sora display font).
