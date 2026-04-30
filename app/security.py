"""JWT issuance + verification.

Two issuers are accepted:

1. **Self-issued RS256** (PRD §6.1) — used by `client_credentials` grants and
   the legacy `password` grant. Verified against our local public key.
2. **Supabase Auth** — used by interactive end-users (email/password, magic
   link, Google OAuth). Modern Supabase projects sign with asymmetric keys
   (ES256/RS256) discoverable via the project's JWKS endpoint; older projects
   sign with HS256 against `SUPABASE_JWT_SECRET`. We try JWKS first and fall
   back to the shared secret.

On first contact with a Supabase JWT we auto-provision a row in `users`
mapped to the default tenant so the rest of the API works unchanged.
"""
from __future__ import annotations

import base64
import logging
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
from app.db.pool import get_pool

log = logging.getLogger(__name__)

SUPABASE_ALGORITHMS = ["RS256", "ES256", "HS256"]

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
        # Lazy JWKS client for Supabase asymmetric keys (modern projects).
        self._supabase_jwks: jwt.PyJWKClient | None = None
        if settings.supabase_url:
            jwks_url = f"{settings.supabase_url}/auth/v1/.well-known/jwks.json"
            try:
                self._supabase_jwks = jwt.PyJWKClient(
                    jwks_url, cache_keys=True, lifespan=3600
                )
            except Exception as exc:  # pragma: no cover
                log.warning("Could not init Supabase JWKS client: %s", exc)

    # ---------- Issuance (self-issued RS256) ----------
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
    def decode_self(
        self, token: str, *, expected_type: str = ACCESS_TOKEN_TYPE
    ) -> dict[str, Any]:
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

    def decode_supabase(self, token: str) -> dict[str, Any]:
        """Verify a Supabase JWT.

        Modern Supabase projects sign with asymmetric keys (ES256/RS256) —
        we resolve the signing key via the project's JWKS endpoint using the
        `kid` header. Legacy projects still use HS256 with a shared secret.
        We try asymmetric first (when a `kid` is present and JWKS is
        available) and fall back to the shared secret otherwise.
        """
        unverified_header = jwt.get_unverified_header(token)
        alg = unverified_header.get("alg", "")
        kid = unverified_header.get("kid")

        # Asymmetric path (modern Supabase): use JWKS to fetch the public key.
        if alg in ("RS256", "ES256") or (kid and self._supabase_jwks):
            if not self._supabase_jwks:
                raise jwt.InvalidTokenError(
                    "Supabase JWKS endpoint unreachable; cannot verify "
                    f"{alg or 'kid-bearing'} token"
                )
            signing_key = self._supabase_jwks.get_signing_key_from_jwt(token).key
            return jwt.decode(
                token,
                signing_key,
                algorithms=[a for a in SUPABASE_ALGORITHMS if a != "HS256"],
                audience=self.settings.supabase_jwt_audience,
                options={"verify_iss": False},
            )

        # HS256 path (legacy): shared secret.
        if not self.settings.supabase_jwt_secret:
            raise jwt.InvalidTokenError(
                "Supabase JWT secret not configured and no JWKS key matched"
            )
        return jwt.decode(
            token,
            self.settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience=self.settings.supabase_jwt_audience,
            options={"verify_iss": False},
        )

    # ---------- JWKS (only for our self-issued keys) ----------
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


def _peek_issuer(token: str) -> str | None:
    """Decode the payload without verifying to inspect the issuer."""
    try:
        unverified = jwt.decode(token, options={"verify_signature": False})
        iss = unverified.get("iss")
        return str(iss) if iss is not None else None
    except Exception:
        return None


async def _provision_supabase_user(
    settings: Settings, claims: dict[str, Any]
) -> str:
    """On first sight of a Supabase user, ensure they exist in our `users`
    table mapped to the default tenant. Returns our internal `tenant_id`."""
    pool = get_pool()
    sub = claims.get("sub")
    email = claims.get("email") or f"{sub}@supabase.local"
    metadata = claims.get("user_metadata") or {}
    name = (
        metadata.get("full_name")
        or metadata.get("name")
        or (email.split("@")[0] if email else "Supabase user")
    )
    async with pool.acquire() as conn:
        async with conn.transaction():
            tenant_row = await conn.fetchrow(
                """
                INSERT INTO tenants (name) VALUES ($1)
                ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                RETURNING id
                """,
                settings.supabase_default_tenant_name,
            )
            tenant_id = str(tenant_row["id"])
            await conn.execute(
                """
                INSERT INTO users (
                    tenant_id, email, name, supabase_user_id, auth_provider
                )
                VALUES ($1, $2, $3, $4::uuid, 'supabase')
                ON CONFLICT (tenant_id, email) DO UPDATE
                  SET supabase_user_id = EXCLUDED.supabase_user_id,
                      auth_provider    = 'supabase'
                """,
                tenant_id,
                email,
                name,
                sub,
            )
            return tenant_id


async def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_service: JWTService = Depends(get_jwt_service),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized("Missing bearer token")

    token = credentials.credentials
    issuer = _peek_issuer(token) or ""

    is_supabase = bool(
        settings.supabase_url
        and (issuer.startswith(settings.supabase_url) or "supabase" in issuer)
    )

    try:
        if is_supabase:
            claims = jwt_service.decode_supabase(token)
            # Augment with our tenant_id (auto-provisioning users on first sight).
            tenant_id = await _provision_supabase_user(settings, claims)
            claims = {**claims, "tenant_id": tenant_id, "typ": ACCESS_TOKEN_TYPE}
            return claims
        else:
            return jwt_service.decode_self(token, expected_type=ACCESS_TOKEN_TYPE)
    except jwt.ExpiredSignatureError as exc:
        raise _unauthorized("Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise _unauthorized(f"Invalid token: {exc}") from exc


async def require_tenant(
    claims: dict[str, Any] = Depends(require_auth),
) -> tuple[dict[str, Any], str]:
    tenant_id = claims.get("tenant_id")
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Token missing tenant_id claim"},
        )
    return claims, str(tenant_id)
