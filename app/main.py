from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.pool import close_pool, init_pool
from app.db.schema import bootstrap_schema, seed_demo
from app.middleware.error_envelope import (
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.request_id import RequestIdMiddleware
from app.routes import auth as auth_routes
from app.routes import health as health_routes
from app.routes import jwks as jwks_routes
from app.routes.v1 import analytics as v1_analytics
from app.routes.v1 import events as v1_events
from app.routes.v1 import jobs as v1_jobs
from app.routes.v1 import users as v1_users


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_pool()
    await bootstrap_schema()
    await seed_demo()
    yield
    await close_pool()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "ConcurServe API — high-performance, JWT-secured platform "
            "(MVP per PRD v1.0). RS256 JWT, async ingestion, rate limiting, "
            "GDPR-compliant PII purge, cursor pagination, idempotency."
        ),
        lifespan=lifespan,
    )

    # CORS — open in dev so the Next.js frontend on :5000 can call the API.
    if settings.cors_allow_all:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=False,
            allow_methods=["*"],
            allow_headers=["*"],
            expose_headers=[
                "X-Request-Id",
                "X-RateLimit-Limit",
                "X-RateLimit-Remaining",
                "Retry-After",
            ],
        )

    # Order matters: outermost first → request_id, then rate limit (so 429s carry an id).
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(RequestIdMiddleware)

    # Error envelope handlers (PRD §7).
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # Routers
    app.include_router(health_routes.router)
    app.include_router(jwks_routes.router)
    app.include_router(auth_routes.router)
    app.include_router(v1_users.router)
    app.include_router(v1_events.router)
    app.include_router(v1_jobs.router)
    app.include_router(v1_analytics.router)

    @app.get("/", tags=["meta"], summary="Service banner")
    def root() -> dict[str, str]:
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "openapi": "/openapi.json",
            "jwks": "/.well-known/jwks.json",
        }

    return app


app = create_app()
