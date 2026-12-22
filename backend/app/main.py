"""WorkPlus AI FastAPI modular monolith entrypoint."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.services.health import build_health_payload


def create_app() -> FastAPI:
    """Create and configure the WorkPlus AI FastAPI application."""
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        description="AI-powered Work Orchestration Platform",
        version=settings.APP_VERSION,
        debug=settings.APP_DEBUG,
    )

    if settings.cors_origins_list:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins_list,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["*"],
        )

    application.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)

    @application.get("/", tags=["root"])
    def root() -> dict[str, str]:
        return {
            "message": f"Welcome to {settings.APP_NAME}",
            "status": "running",
            "version": settings.APP_VERSION,
        }

    @application.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        return build_health_payload(settings)

    return application


app = create_app()
