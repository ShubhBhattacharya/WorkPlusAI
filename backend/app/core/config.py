"""Application settings loaded safely from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed environment configuration for WorkPlus AI backend."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_NAME: str = "WorkPlus AI"
    APP_VERSION: str = "0.2.0"
    APP_ENV: Literal["development", "test", "staging", "production"] = "development"
    APP_DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Comma-separated string or JSON list supported by pydantic-settings;
    # keep string parsing explicit so plain `.env` values work cleanly.
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Intentionally empty by default so no credentials are ever hardcoded.
    # Application startup and `/health` work without a live DB configured.
    DATABASE_URL: str | None = Field(default=None)

    # Optional separate owner/migration URL so runtime DATABASE_URL can use a
    # dedicated non-superuser, non-BYPASSRLS PostgreSQL role.
    MIGRATION_DATABASE_URL: str | None = Field(default=None)

    DB_POOL_SIZE: int = Field(default=5, ge=1, le=50)
    DB_MAX_OVERFLOW: int = Field(default=10, ge=0, le=100)
    DB_ECHO: bool = False

    @field_validator("DATABASE_URL", "MIGRATION_DATABASE_URL")
    @classmethod
    def validate_database_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        allowed_prefixes = (
            "postgresql+psycopg://",
            "postgresql://",
            "sqlite://",
            "sqlite+pysqlite://",
        )
        if not cleaned.startswith(allowed_prefixes):
            raise ValueError(
                "DATABASE_URL must use a supported scheme "
                "(postgresql+psycopg://, postgresql://, or sqlite://)."
            )
        return cleaned

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_database_configured(self) -> bool:
        """Return True when a non-placeholder DATABASE_URL is configured."""
        if not self.DATABASE_URL:
            return False
        placeholder_markers = ("REPLACE_WITH_", "CHANGE_ME")
        return not any(marker in self.DATABASE_URL for marker in placeholder_markers)

    @property
    def is_migration_database_configured(self) -> bool:
        """Return True when a non-placeholder MIGRATION_DATABASE_URL is configured."""
        if not self.MIGRATION_DATABASE_URL:
            return False
        placeholder_markers = ("REPLACE_WITH_", "CHANGE_ME")
        return not any(marker in self.MIGRATION_DATABASE_URL for marker in placeholder_markers)

    @property
    def database_backend(self) -> str:
        """Return non-sensitive dialect label without exposing credentials or host."""
        if not self.DATABASE_URL:
            return "unconfigured"
        if self.DATABASE_URL.startswith("sqlite"):
            return "sqlite"
        if self.DATABASE_URL.startswith("postgresql"):
            return "postgresql"
        return "unknown"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
