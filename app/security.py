from __future__ import annotations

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


def _ensure_keypair(keys_dir: str) -> tuple[bytes, bytes]:
    """Load or generate an RSA keypair used to sign RS256 JWTs.

    For real environments, keys must come from a secret manager (per PRD).
    This dev stub auto-generates and caches a keypair on disk.
    """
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


class JWTService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.private_key, self.public_key = _ensure_keypair(settings.keys_dir)

    def issue_access_token(self, subject: str, scopes: list[str] | None = None) -> dict[str, Any]:
        now = int(time.time())
        payload: dict[str, Any] = {
            "iss": self.settings.jwt_issuer,
            "aud": self.settings.jwt_audience,
            "sub": subject,
            "iat": now,
            "nbf": now,
            "exp": now + self.settings.jwt_access_ttl_seconds,
            "jti": str(uuid.uuid4()),
            "scope": " ".join(scopes or []),
        }
        token = jwt.encode(payload, self.private_key, algorithm=self.settings.jwt_algorithm)
        return {
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": self.settings.jwt_access_ttl_seconds,
        }

    def decode(self, token: str) -> dict[str, Any]:
        return jwt.decode(
            token,
            self.public_key,
            algorithms=[self.settings.jwt_algorithm],
            audience=self.settings.jwt_audience,
            issuer=self.settings.jwt_issuer,
        )


_jwt_service: JWTService | None = None


def get_jwt_service(settings: Settings = Depends(get_settings)) -> JWTService:
    global _jwt_service
    if _jwt_service is None:
        _jwt_service = JWTService(settings)
    return _jwt_service


def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_service: JWTService = Depends(get_jwt_service),
) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return jwt_service.decode(credentials.credentials)
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=401, detail="Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status_code=401, detail=f"Invalid token: {exc}") from exc
