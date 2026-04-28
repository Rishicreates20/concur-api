from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.security import JWTService, get_jwt_service, require_auth

router = APIRouter(prefix="/auth", tags=["auth"])


class TokenRequest(BaseModel):
    """Dev-only token request. Replace with OIDC/Keycloak flow in Phase 2 (per PRD)."""

    username: str = Field(..., min_length=1, max_length=128, examples=["demo"])
    password: str = Field(..., min_length=1, max_length=256, examples=["demo"])
    scopes: list[str] = Field(default_factory=list, examples=[["read:profile"]])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


@router.post("/token", response_model=TokenResponse, summary="Issue a dev RS256 JWT")
def issue_token(
    body: TokenRequest,
    jwt_service: JWTService = Depends(get_jwt_service),
) -> TokenResponse:
    # Stub authentication: any non-empty username/password works in dev.
    # Replace with Keycloak / OIDC verification before production.
    if not body.username or not body.password:
        raise HTTPException(status_code=400, detail="username and password are required")
    token = jwt_service.issue_access_token(subject=body.username, scopes=body.scopes)
    return TokenResponse(**token)


@router.get("/me", summary="Return claims from the bearer token")
def me(claims: dict[str, Any] = Depends(require_auth)) -> dict[str, Any]:
    return {"claims": claims}
