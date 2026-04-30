from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ConcurServe API"
    app_version: str = "0.1.0"
    environment: str = "development"

    # JWT (RS256, per PRD §6.1)
    jwt_issuer: str = "concurserve-api"
    jwt_audience: str = "concurserve-clients"
    jwt_algorithm: str = "RS256"
    jwt_access_ttl_seconds: int = 60 * 15        # 15 min (PRD)
    jwt_refresh_ttl_seconds: int = 60 * 60 * 24 * 7  # 7 days (PRD)
    jwt_kid: str = "concurserve-key-1"

    keys_dir: str = ".keys"

    # Database (Replit Postgres). DATABASE_URL is provided as env var.
    database_url: str = ""
    db_pool_min_size: int = 2
    db_pool_max_size: int = 10

    # Rate limiting (PRD §6.4)
    rate_limit_per_client_per_minute: int = 1000
    rate_limit_per_tenant_per_minute: int = 5000

    # CORS — frontend dev origin (Replit dev domain or localhost:5000).
    cors_allow_all: bool = True

    # Supabase Auth (HS256 JWTs verified against the project JWT secret).
    supabase_url: str = ""
    supabase_jwt_secret: str = ""
    supabase_jwt_audience: str = "authenticated"
    supabase_default_tenant_name: str = "Acme Corp"

    # Demo seeding
    seed_demo_data: bool = True
    demo_username: str = "demo"
    demo_password: str = "demo"
    demo_tenant_name: str = "Acme Corp"
    demo_client_id: str = "demo-client"
    demo_client_secret: str = "demo-secret"


@lru_cache
def get_settings() -> Settings:
    return Settings()
