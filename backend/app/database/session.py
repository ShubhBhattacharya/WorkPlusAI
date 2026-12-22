"""SQLAlchemy 2 engine, session factory, and tenant-context PostgreSQL helper.

Important:
- Engine creation is lazy so importing the FastAPI app or running `/health`
  never requires an active database connection.
- On PostgreSQL, `apply_tenant_context` sets a transaction-local GUC
  (`app.current_organization_id`) via `SET LOCAL` so RLS policies can scope
  queries strictly to the active organization once a non-superuser runtime DB
  role and Phase 2B authentication are wired up.
"""

from __future__ import annotations

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.core.exceptions import ConfigurationError
from app.core.tenant import TenantContext


def build_engine(database_url: str, *, echo: bool = False, pool_size: int = 5, max_overflow: int = 10) -> Engine:
    """Create a configured SQLAlchemy 2 Engine for PostgreSQL or SQLite tests."""
    is_sqlite = database_url.startswith("sqlite")

    kwargs: dict[str, object] = {
        "echo": echo,
        "future": True,
    }
    if not is_sqlite:
        kwargs["pool_pre_ping"] = True
        kwargs["pool_size"] = pool_size
        kwargs["max_overflow"] = max_overflow

    engine = create_engine(database_url, **kwargs)

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _enable_sqlite_fks(dbapi_conn: object, _record: object) -> None:
            cursor = dbapi_conn.cursor()  # type: ignore[attr-defined]
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the lazily initialized singleton SQLAlchemy engine."""
    settings: Settings = get_settings()
    if not settings.is_database_configured or settings.DATABASE_URL is None:
        raise ConfigurationError(
            "DATABASE_URL is not configured with a valid non-placeholder connection string."
        )
    return build_engine(
        settings.DATABASE_URL,
        echo=settings.DB_ECHO,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
    )


def get_session_factory(engine: Engine | None = None) -> sessionmaker[Session]:
    """Create a sessionmaker bound to the provided or default engine."""
    target_engine = engine if engine is not None else get_engine()
    return sessionmaker(
        bind=target_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        class_=Session,
    )


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a database session and closing it safely."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def apply_tenant_context(session: Session, context: TenantContext) -> None:
    """Bind the active organization ID to the current PostgreSQL transaction.

    Uses `set_config(..., is_local=true)` so the context resets automatically
    at transaction end and cannot leak across pooled connections.
    On SQLite unit tests, this is a no-op because SQLite does not support RLS
    or session GUCs; application-layer tenant checks still run on every dialect.
    """
    bind = session.get_bind()
    if bind is not None and bind.dialect.name == "postgresql":
        session.execute(
            text("SELECT set_config('app.current_organization_id', :org_id, true)"),
            {"org_id": str(context.organization_id)},
        )
