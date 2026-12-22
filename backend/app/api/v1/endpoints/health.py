"""Health and database readiness endpoints (safe, non-sensitive responses)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status

from app.core.config import Settings, get_settings
from app.schemas.common import HealthResponse, ReadinessResponse
from app.services.health import build_health_payload, check_database_readiness

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    """Liveness probe confirming the FastAPI process is running."""
    return build_health_payload(settings)


@router.get("/health/ready", response_model=ReadinessResponse)
def readiness_check(
    response: Response,
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    """Readiness probe reporting whether PostgreSQL is configured and reachable."""
    payload = check_database_readiness(settings)
    if payload["status"] != "ready":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return payload
