"""Application health and database readiness inspection service."""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import Settings
from app.database.session import get_engine


def build_health_payload(settings: Settings) -> dict[str, str]:
    """Return safe non-sensitive liveness payload."""
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


def check_database_readiness(settings: Settings) -> dict[str, object]:
    """Check whether the database is configured and reachable without leaking URLs."""
    if not settings.is_database_configured:
        return {
            "status": "degraded",
            "database_configured": False,
            "database_reachable": False,
            "database_backend": settings.database_backend,
            "detail": "DATABASE_URL is not configured with non-placeholder credentials.",
        }

    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {
            "status": "ready",
            "database_configured": True,
            "database_reachable": True,
            "database_backend": settings.database_backend,
            "detail": "Database connection verified.",
        }
    except SQLAlchemyError:
        return {
            "status": "degraded",
            "database_configured": True,
            "database_reachable": False,
            "database_backend": settings.database_backend,
            "detail": "Database connection check failed.",
        }
