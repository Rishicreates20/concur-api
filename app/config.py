from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ConcurServe API"
    app_version: str = "0.1.0"
    environment: str = "development"

    jwt_issuer: str = "concurserve-api"
    jwt_audience: str = "concurserve-clients"
    jwt_algorithm: str = "RS256"
    jwt_access_ttl_seconds: int = 60 * 60

    keys_dir: str = ".keys"


@lru_cache
def get_settings() -> Settings:
    return Settings()
