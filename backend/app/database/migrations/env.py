"""Alembic migration environment loading settings and ORM metadata safely."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import get_settings
from app.core.exceptions import ConfigurationError
from app.models import Base  # Ensures all 16 models are registered on Base.metadata

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _resolve_database_url(*, allow_missing_for_offline: bool = False) -> str | None:
    ini_url = config.get_main_option("sqlalchemy.url")
    if ini_url and ini_url.strip():
        return ini_url.strip()

    settings = get_settings()
    if settings.is_migration_database_configured and settings.MIGRATION_DATABASE_URL:
        return settings.MIGRATION_DATABASE_URL
    if settings.is_database_configured and settings.DATABASE_URL:
        return settings.DATABASE_URL

    if allow_missing_for_offline:
        return None

    raise ConfigurationError(
        "DATABASE_URL must be configured with non-placeholder credentials to run online migrations."
    )


def run_migrations_offline() -> None:
    """Generate migration SQL without connecting to a live database."""
    url = _resolve_database_url(allow_missing_for_offline=True)
    if url:
        context.configure(
            url=url,
            target_metadata=target_metadata,
            literal_binds=True,
            dialect_opts={"paramstyle": "named"},
            compare_type=True,
            compare_server_default=True,
        )
    else:
        # Allows `alembic upgrade head --sql` against PostgreSQL DDL without credentials.
        context.configure(
            dialect_name="postgresql",
            target_metadata=target_metadata,
            literal_binds=True,
            dialect_opts={"paramstyle": "named"},
            compare_type=True,
            compare_server_default=True,
        )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations against a configured database connection."""
    url = _resolve_database_url(allow_missing_for_offline=False)
    assert url is not None

    section = config.get_section(config.config_ini_section, {})
    section["sqlalchemy.url"] = url

    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
