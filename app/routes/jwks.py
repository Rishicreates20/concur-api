from fastapi import APIRouter, Depends

from app.security import JWTService, get_jwt_service

router = APIRouter(tags=["auth"])


@router.get("/.well-known/jwks.json", summary="JSON Web Key Set (RS256 public keys)")
def jwks(jwt_service: JWTService = Depends(get_jwt_service)) -> dict:
    return jwt_service.jwks()
