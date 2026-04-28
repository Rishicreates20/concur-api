# ConcurServe API

Minimal FastAPI starter scaffold for the ConcurServe API project, based on
PRD v1.0 (see `output.txt` for the extracted PRD and tech-stack docs).

This is a **starter skeleton only** — none of the platform features described
in the PRD (multi-tenant DB schemas, Keycloak/OIDC, MongoDB analytics, Redis
rate limiting, Kubernetes deployment, etc.) are implemented yet.

## Stack (current)
- Python 3.12
- FastAPI + Uvicorn
- PyJWT (RS256) for JWT issuance/verification

## Project layout
```
app/
  main.py          # FastAPI app factory + root banner
  config.py        # Pydantic settings (env-driven)
  security.py      # RS256 keypair management + JWT issue/verify deps
  routes/
    health.py      # /healthz, /readyz
    auth.py        # POST /auth/token, GET /auth/me
requirements.txt
```

## Endpoints
- `GET  /`           — service banner with links to docs
- `GET  /docs`       — Swagger UI (interactive API explorer)
- `GET  /healthz`    — liveness probe
- `GET  /readyz`     — readiness probe
- `POST /auth/token` — dev-only token issuance (any non-empty user/pass works)
- `GET  /auth/me`    — returns claims from a valid bearer token

## Local run
The Replit workflow `Start application` runs:
```
uvicorn app.main:app --host 0.0.0.0 --port 5000
```

On first start the service generates an RSA keypair under `.keys/` for signing
JWTs. That directory is gitignored. In production these should come from a
secret manager (per PRD §Secrets).

## Notes for next steps (not yet done)
- Replace dev `/auth/token` with real OIDC verification (Keycloak per PRD).
- Add PostgreSQL (transactional) + MongoDB (events) + Valkey (cache/rate-limit).
- Add per-tenant rate limiting + structured logging + OpenTelemetry.
