# ConcurServe API

A JWT-secured, async-first API platform built per **PRD v1.0** — designed to
serve mobile apps, third-party integrators, internal analytics pipelines, and
SSO consumers concurrently. Targets sub-200 ms P95 reads at 1,000 RPS with a
99.9 % SLA.

This monorepo contains:

- **`app/`** — FastAPI backend (Python 3.12, asyncpg, PyJWT)
- **`web/`** — Next.js 15 frontend (App Router, React 19, Tailwind v4)
  implementing the full design system from the design doc

---

## Quick start

The repo runs on Replit with two pre-configured workflows:

| Workflow            | Command                                                                                                                       | Port |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---- |
| `Backend API`       | `uvicorn app.main:app --host 0.0.0.0 --port 8000`                                                                             | 8000 |
| `Start application` | `cd web && NEXT_PUBLIC_SUPABASE_URL="$SUPABASE_URL" NEXT_PUBLIC_SUPABASE_ANON_KEY="$SUPABASE_ANON_KEY" npm run dev`           | 5000 |

Open the preview at port **5000** for the dashboard, or hit
`http://localhost:8000/docs` for the OpenAPI explorer.

### Required environment variables

| Variable                    | Source                | Used by  |
| --------------------------- | --------------------- | -------- |
| `DATABASE_URL`              | Replit Postgres       | backend  |
| `SUPABASE_URL`              | Supabase project URL  | both     |
| `SUPABASE_ANON_KEY`         | Supabase anon key     | frontend |
| `SUPABASE_JWT_SECRET`       | Supabase JWT secret   | backend  |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role | backend  |

The backend self-generates an RS256 keypair on first boot for its own
machine-to-machine tokens and exposes the public key via
`/.well-known/jwks.json`.

---

## Authentication model

Two parallel auth schemes coexist; the backend auto-detects the token type
from its `iss` claim.

### 1. End-user auth → **Supabase**

The frontend uses `@supabase/ssr` so the session cookie is read server-side.
The login page (`/login`) offers three tabs:

1. **Email + password** (sign in / sign up)
2. **Magic link** (passwordless email)
3. **Google OAuth** *(enable in Supabase dashboard → Auth → Providers → Google,
   then add `https://<your-domain>/auth/callback` as a redirect URL)*

OAuth + magic-link callbacks are handled by `web/app/auth/callback/route.ts`,
which exchanges the one-time code for a session and forwards to `?next=`.

On first sight of any Supabase user, the backend auto-provisions a row in
`users` linked to the default tenant (`Acme Corp`) and stamps
`auth_provider='supabase'` + `supabase_user_id`.

### 2. Machine-to-machine → self-issued RS256

`POST /auth/token` with `grant_type=client_credentials` returns an RS256 JWT
verifiable against the JWKS endpoint. Demo credentials are seeded on first
boot:

- Client ID: `demo-client`
- Client secret: `demo-secret`

The legacy `password` grant is also kept for the seeded `demo` / `demo` user
so backend smoke tests work without a Supabase round-trip.

---

## Backend API surface

All v1 routes require a Bearer token. Standard error envelope:

```json
{ "code": "UNAUTHORIZED", "message": "Missing bearer token", "request_id": "..." }
```

### Auth

| Method | Path                       | Notes                                          |
| ------ | -------------------------- | ---------------------------------------------- |
| POST   | `/auth/token`              | `password` or `client_credentials` grants      |
| POST   | `/auth/refresh`            | Rotate refresh token                           |
| GET    | `/.well-known/jwks.json`   | Public RS256 key for self-issued tokens        |

### v1

| Method | Path                                   | Notes                                                 |
| ------ | -------------------------------------- | ----------------------------------------------------- |
| GET    | `/v1/users`                            | List users in tenant                                  |
| POST   | `/v1/users`                            | Create user                                           |
| GET    | `/v1/users/{id}`                       | Fetch one                                             |
| PATCH  | `/v1/users/{id}`                       | Partial update                                        |
| DELETE | `/v1/users/{id}`                       | GDPR purge (anonymise + audit row)                    |
| POST   | `/v1/events`                           | `202 Accepted` — async ingest, idempotency-key aware  |
| GET    | `/v1/events`                           | Cursor-paginated list (`?cursor=&limit=&event_type=`) |
| GET    | `/v1/jobs/{id}`                        | Background job status                                 |
| GET    | `/v1/analytics/aggregate`              | `?metric=events|signups&bucket=hour|day`              |

### Cross-cutting middleware

- `request_id` — UUID injected into every response header + log line
- `error envelope` — uniform `{code, message, request_id}` shape
- `rate_limit` — sliding window per client/IP, returns `429` with
  `X-RateLimit-Remaining` + `Retry-After`
- `tenant_resolver` — pulls tenant from JWT, attaches to request state

---

## Frontend pages

| Path                  | Notes                                                  |
| --------------------- | ------------------------------------------------------ |
| `/`                   | Landing page with hero, features, design tokens demo   |
| `/login`              | Three-mode auth + Google OAuth                         |
| `/auth/callback`      | OAuth / magic-link return — exchanges code for session |
| `/auth/auth-error`    | Friendly failure page                                  |
| `/dashboard`          | Live metrics, throughput chart, recent events          |
| `/dashboard/events`   | Cursor-paginated event log                             |
| `/docs`               | API reference styled to match the dashboard            |
| `/api/proxy/[...]`    | Server-side passthrough that auto-attaches Bearer JWT  |

The design system uses **Sora** (display) + **DM Sans** (body), an ambient
blob/glassmorphism aesthetic, and a token-driven CSS layer with light/dark
parity.

---

## Repository layout

```
app/                       FastAPI backend
├── config.py              Settings (Supabase + DB + JWT)
├── main.py                App factory, lifespan, middleware wiring
├── security.py            Dual JWT verifier (RS256 self / HS256 Supabase)
├── idempotency.py         Idempotency-Key handling for /v1/events POST
├── audit.py               Audit log writer
├── db/                    asyncpg pool + schema bootstrap
├── middleware/            request_id, error envelope, rate limit, tenant
├── routes/                auth, users, events, jobs, analytics, jwks
└── jobs/                  Background worker stubs

web/                       Next.js 15 frontend
├── app/                   App Router pages + route handlers
├── components/            Sidebar, MetricCard, EventsChart, EventEmitter, …
├── lib/
│   ├── api.ts             Server-side backend client (auto-Bearer)
│   └── supabase/          client.ts, server.ts, middleware.ts, config.ts
└── middleware.ts          Refreshes Supabase session cookie on every request

attached_assets/           PRD + design doc (read-only references)
replit.md                  Long-form project memory for the Replit agent
```

---

## Development notes

- Schema migrations run automatically on backend startup (idempotent
  `CREATE TABLE IF NOT EXISTS` + `ALTER TABLE … ADD COLUMN IF NOT EXISTS`).
- The asyncpg pool registers a JSONB codec so `payload` columns round-trip as
  Python dicts without manual `json.loads`.
- Server-rendered dashboard pages call `supabase.auth.getUser()` first and
  redirect to `/login?next=…` before any backend fetch — keeps logs clean and
  avoids 401 noise during the redirect race.
- The Supabase anon key is **safe to ship to the browser** (Supabase Row-Level
  Security is the actual guard). The service-role key never leaves the server.

---

## Deployment

When ready, use Replit's **Publish** flow. The backend listens on port 8000
(internal) and the frontend on port 5000 (public). Add the published domain to
your Supabase project's **Auth → URL Configuration → Redirect URLs** so OAuth
flows resolve correctly in production.
