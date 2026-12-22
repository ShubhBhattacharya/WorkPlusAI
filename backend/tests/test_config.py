"""Tests for safe Pydantic Settings configuration and database URL validation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.exceptions import ConfigurationError
from app.database.session import get_engine


def test_default_settings_do_not_contain_credentials() -> None:
    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.DATABASE_URL is None
    assert settings.is_database_configured is False
    assert settings.database_backend == "unconfigured"
    assert settings.APP_NAME == "WorkPlus AI"


def test_placeholder_database_url_treated_as_unconfigured() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        DATABASE_URL="postgresql+psycopg://REPLACE_WITH_LOCAL_DB_USER:REPLACE_WITH_LOCAL_DB_PASSWORD@localhost:5432/workplus_dev",
    )
    assert settings.is_database_configured is False
    assert settings.database_backend == "postgresql"


def test_valid_postgres_url_recognized() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        DATABASE_URL="postgresql+psycopg://localdev:localdev@127.0.0.1:5432/workplus_test",
    )
    assert settings.is_database_configured is True
    assert settings.database_backend == "postgresql"


def test_invalid_database_scheme_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, DATABASE_URL="mysql://user:pass@localhost/db")  # type: ignore[call-arg]


def test_cors_origins_parsing() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        CORS_ORIGINS="http://localhost:5173, http://127.0.0.1:5173 ",
    )
    assert settings.cors_origins_list == ["http://localhost:5173", "http://127.0.0.1:5173"]


def test_get_engine_raises_without_configured_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr(
        "app.database.session.get_settings",
        lambda: Settings(_env_file=None),  # type: ignore[call-arg]
    )
    get_engine.cache_clear()
    with pytest.raises(ConfigurationError):
        get_engine()
