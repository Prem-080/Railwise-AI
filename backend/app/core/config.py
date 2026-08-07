"""Application settings loaded from environment / .env (pydantic-settings)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "RailWise AI"
    app_version: str = "0.2.0"
    api_prefix: str = "/api"

    # Neon Postgres by default; SQLite works for offline demos/tests.
    database_url: str = "sqlite:///./railwise.db"

    # Comma-separated string or JSON list of allowed frontend origins.
    cors_origins: str = '["http://localhost:5173","http://localhost:3000"]'

    seed_on_startup: bool = True
    seed_path: str | None = None

    @property
    def cors_origin_list(self) -> list[str]:
        raw = self.cors_origins.strip()
        if raw.startswith("["):
            import json

            return json.loads(raw)
        return [o.strip() for o in raw.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
