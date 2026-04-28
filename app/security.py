"""RS256 JWT issuance, verification, and JWKS construction (PRD §6.1)."""
from __future__ import annotations

import base64
import os
import time
import uuid
from pathlib import Path
from typing import Any

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import Settings, get_settings

bearer_scheme = HTTPBearer(auto_error=False)

ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"


def _ensure_keypair(keys_dir: str) -> tuple[bytes, bytes]:
    path = Path(keys_dir)
    path.mkdir(parents=True, exist_ok=True)
    private_path = path / "jwt_private.pem"
    public_path = path / "jwt_public.pem"
    if private_path.exists() and public_path.exists():
        return private_path.read_bytes(), public_path.read_bytes()
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    private_path.write_bytes(private_pem)
    public_path.write_bytes(public_pem)
    os.chmod(private_path, 0o600)
    return private_pem, public_pem


def _b64url_uint(value: int) -> str:
    raw = value.to_bytes((value.bit_length() + 7) // 8, "big")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


class JWTService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.private_pem, self.public_pem = _ensure_keypair(settings.keys_dir)
        self._public_key = serialization.load_pem_public_key(self.public_pem)

    # ---------- Issuance ----------
    def _encode(self, payload: dict[str, Any]) -> str:
        return jwt.encode(
            payload,
            self.private_pem,
            algorithm=self.settings.jwt_algorithm,
            headers={"kid": self.settings.jwt_kid},
        )

    def issue_pair(
        self,
        *,
        subject: str,
        tenant_id: str | None,
        scopes: list[str] | None = None,
        client_id: str | None = None,
    ) -> dict[str, Any]:
        now = int(time.time())
        common = {
            "iss": self.settings.jwt_issuer,
            "aud": self.settings.jwt_audience,
            "sub": subject,
            "tenant_id": tenant_id,
            "client_id": client_id,
            "scope": " ".join(scopes or []),
        }
        access = {
            **common,
            "iat": now,
            "nbf": now,
            "exp": now + self.settings.jwt_access_ttl_seconds,
            "jti": str(uuid.uuid4()),
            "typ": ACCESS_TOKEN_TYPE,
        }
        refresh = {
            **common,
            "iat": now,
            "nbf": now,
            "exp": now + self.settings.jwt_refresh_ttl_seconds,
            "jti": str(uuid.uuid4()),
            "typ": REFRESH_TOKEN_TYPE,
        }
        return {
            "access_token": self._encode(access),
            "refresh_token": self._encode(refresh),
            "token_type": "Bearer",
            "expires_in": self.settings.jwt_access_ttl_seconds,
        }

    # ---------- Verification ----------
    def decode(self, token: str, *, expected_type: str = ACCESS_TOKEN_TYPE) -> dict[str, Any]:
        claims = jwt.decode(
            token,
            self.public_pem,
            algorithms=[self.settings.jwt_algorithm],
            audience=self.settings.jwt_audience,
            issuer=self.settings.jwt_issuer,
        )
        if claims.get("typ") != expected_type:
            raise jwt.InvalidTokenError(f"Expected token type {expected_type}")
        return claims

    # ---------- JWKS ----------
    def jwks(self) -> dict[str, Any]:
        numbers = self._public_key.public_numbers()  # type: ignore[union-attr]
        return {
            "keys": [
                {
                    "kty": "RSA",
                    "use": "sig",
                    "alg": self.settings.jwt_algorithm,
                    "kid": self.settings.jwt_kid,
                    "n": _b64url_uint(numbers.n),
                    "e": _b64url_uint(numbers.e),
                }
            ]
        }


_jwt_service: JWTService | None = None


def get_jwt_service(settings: Settings = Depends(get_settings)) -> JWTService:
    global _jwt_service
    if _jwt_service is None:
        _jwt_service = JWTService(settings)
    return _jwt_service


def _unauthorized(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"code": "UNAUTHORIZED", "message": message},
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_service: JWTService = Depends(get_jwt_service),
) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized("Missing bearer token")
    try:
        return jwt_service.decode(credentials.credentials, expected_type=ACCESS_TOKEN_TYPE)
    except jwt.ExpiredSignatureError as exc:
        raise _unauthorized("Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise _unauthorized(f"Invalid token: {exc}") from exc


def require_tenant(claims: dict[str, Any] = Depends(require_auth)) -> tuple[dict[str, Any], str]:
    tenant_id = claims.get("tenant_id")
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Token missing tenant_id claim"},
        )
    return claims, str(tenant_id)
