"""Common reusable Pydantic v2 schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ORMBaseSchema(BaseModel):
    """Base schema supporting ORM attribute loading."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)


class TimestampedSchema(ORMBaseSchema):
    id: UUID
    created_at: datetime
    updated_at: datetime


class HealthResponse(BaseModel):
    status: str
    application: str
    version: str
    environment: str


class ReadinessResponse(BaseModel):
    status: str
    database_configured: bool
    database_reachable: bool
    database_backend: str
    detail: str
