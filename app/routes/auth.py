"""Auth endpoints (PRD §6.1).

Dev-only password grant + client_credentials grant. In production these are
replaced by Keycloak's OIDC flow; the JWT verification middleware (see
app.security) does not change."""
from __future__ import annotations

import hashlib
from typing import Any, Literal

import jwt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.db.pool import get_pool
from app.security import (
    REFRESH_TOKEN_TYPE,
    JWTService,
    get_jwt_service,
    require_auth,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _h(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


class TokenRequest(BaseModel):
    grant_type: Literal["password", "client_credentials"] = "password"
    username: str | None = Field(default=None, examples=["demo"])
    password: str | None = Field(default=None, examples=["demo"])
    client_id: str | None = Field(default=None, examples=["demo-client"])
    client_secret: str | None = Field(default=None, examples=["demo-secret"])
    scopes: list[str] = Field(default_factory=list)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/token", response_model=TokenResponse, summary="Issue an RS256 JWT pair")
async def issue_token(
    body: TokenRequest,
    jwt_service: JWTService = Depends(get_jwt_service),
) -> TokenResponse:
    pool = get_pool()
    if body.grant_type == "password":
        if not body.username or not body.password:
            raise HTTPException(
                status_code=400,
                detail={"code": "BAD_REQUEST", "message": "username and password required"},
            )
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT u.id, u.tenant_id, u.password_hash, u.deleted_at
                  FROM users u
                 WHERE u.email = $1 OR u.email LIKE $2
                """,
                body.username,
                f"{body.username}@%",
            )
        if not row or row["deleted_at"] is not None or row["password_hash"] != _h(body.password):
            raise HTTPException(
                status_code=401,
                detail={"code": "UNAUTHORIZED", "message": "Invalid credentials"},
            )
        return TokenResponse(
            **jwt_service.issue_pair(
                subject=str(row["id"]),
                tenant_id=str(row["tenant_id"]),
                scopes=body.scopes,
            )
        )

    # client_credentials
    if not body.client_id or not body.client_secret:
        raise HTTPException(
            status_code=400,
            detail={"code": "BAD_REQUEST", "message": "client_id and client_secret required"},
        )
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT tenant_id, client_secret_hash FROM api_clients WHERE client_id = $1",
            body.client_id,
        )
    if not row or row["client_secret_hash"] != _h(body.client_secret):
        raise HTTPException(
            status_code=401,
            detail={"code": "UNAUTHORIZED", "message": "Invalid client credentials"},
        )
    return TokenResponse(
        **jwt_service.issue_pair(
            subject=body.client_id,
            tenant_id=str(row["tenant_id"]) if row["tenant_id"] else None,
            scopes=body.scopes,
            client_id=body.client_id,
        )
    )


@router.post("/refresh", response_model=TokenResponse, summary="Rotate refresh token")
async def refresh(
    body: RefreshRequest,
    jwt_service: JWTService = Depends(get_jwt_service),
) -> TokenResponse:
    try:
        claims = jwt_service.decode_self(body.refresh_token, expected_type=REFRESH_TOKEN_TYPE)
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=401,
            detail={"code": "UNAUTHORIZED", "message": "Refresh token expired"},
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=401,
            detail={"code": "UNAUTHORIZED", "message": f"Invalid refresh token: {exc}"},
        ) from exc

    return TokenResponse(
        **jwt_service.issue_pair(
            subject=claims["sub"],
            tenant_id=claims.get("tenant_id"),
            scopes=(claims.get("scope") or "").split() or None,
            client_id=claims.get("client_id"),
        )
    )


@router.get("/me", summary="Return claims from the bearer token")
def me(claims: dict[str, Any] = Depends(require_auth)) -> dict[str, Any]:
    return {"claims": claims}
