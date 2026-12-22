"""Pydantic v2 schemas for notifications, audit logs, website scans, and integrations."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import (
    FindingSeverity,
    IntegrationStatus,
    NotificationType,
    ScanStatus,
)
from app.schemas.common import TimestampedSchema


class NotificationRead(TimestampedSchema):
    organization_id: UUID
    recipient_user_id: UUID
    notification_type: NotificationType
    title: str
    message: str
    is_read: bool
    read_at: datetime | None


class AuditLogRead(TimestampedSchema):
    organization_id: UUID
    actor_user_id: UUID | None
    action: str
    resource_type: str
    resource_id: UUID | None
    details: dict[str, object]


class WebsiteScanCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    target_url: str = Field(min_length=8, max_length=1024, pattern=r"^https?://.+")
    authorization_confirmed: bool
    project_id: UUID | None = None


class ScanFindingRead(TimestampedSchema):
    organization_id: UUID
    scan_id: UUID
    category: str
    severity: FindingSeverity
    title: str
    description: str
    recommendation: str | None


class IntegrationRead(TimestampedSchema):
    organization_id: UUID
    provider_key: str
    display_name: str
    category: str
    status: IntegrationStatus
    last_synced_at: datetime | None
    # Note: secret_ref and raw secrets are intentionally excluded from API read schemas.


class WebsiteScanRead(TimestampedSchema):
    organization_id: UUID
    project_id: UUID | None
    target_url: str
    authorization_confirmed: bool
    status: ScanStatus
    started_at: datetime | None
    completed_at: datetime | None
