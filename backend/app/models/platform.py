"""Platform ORM models: notifications, audit logs, website scans, findings, and integrations."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import (
    FindingSeverity,
    IntegrationStatus,
    NotificationType,
    ScanStatus,
)
from app.database.base import (
    Base,
    JSONType,
    TenantOwnedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    enum_column_type,
)


class Notification(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """In-app notification delivered to a user within an organization scope."""

    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notifications_org_recipient_read", "organization_id", "recipient_user_id", "is_read"),
    )

    recipient_user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    notification_type: Mapped[NotificationType] = mapped_column(
        enum_column_type(NotificationType, constraint_name="notification_type"),
        nullable=False,
        default=NotificationType.SYSTEM,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    resource_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    resource_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuditLog(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Traceable record of security-relevant and operational actions."""

    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_org_created", "organization_id", "created_at"),
        Index("ix_audit_logs_org_resource", "organization_id", "resource_type", "resource_id"),
    )

    actor_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    details: Mapped[dict[str, object]] = mapped_column(JSONType, default=dict, nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)


class WebsiteScan(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Authorized website audit scan job (future phase capability)."""

    __tablename__ = "website_scans"
    __table_args__ = (
        UniqueConstraint("organization_id", "id", name="org_id"),
        Index("ix_website_scans_org_status", "organization_id", "status"),
    )

    project_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    requested_by_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    target_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    authorization_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[ScanStatus] = mapped_column(
        enum_column_type(ScanStatus, constraint_name="status"),
        nullable=False,
        default=ScanStatus.QUEUED,
    )
    summary: Mapped[dict[str, object] | None] = mapped_column(JSONType, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    findings: Mapped[list[ScanFinding]] = relationship(
        back_populates="scan",
        cascade="all, delete-orphan",
    )


class ScanFinding(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Individual finding produced by an authorized website scan."""

    __tablename__ = "scan_findings"
    __table_args__ = (
        Index("ix_scan_findings_org_scan", "organization_id", "scan_id"),
        Index("ix_scan_findings_org_severity", "organization_id", "severity"),
    )

    scan_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("website_scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[FindingSeverity] = mapped_column(
        enum_column_type(FindingSeverity, constraint_name="severity"),
        nullable=False,
        default=FindingSeverity.INFO,
    )
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence: Mapped[dict[str, object] | None] = mapped_column(JSONType, nullable=True)

    scan: Mapped[WebsiteScan] = relationship(back_populates="findings")


class Integration(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Organization-level external integration metadata (no raw secrets stored here)."""

    __tablename__ = "integrations"
    __table_args__ = (
        UniqueConstraint("organization_id", "provider_key", name="org_provider"),
    )

    provider_key: Mapped[str] = mapped_column(String(80), nullable=False)
    display_name: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[IntegrationStatus] = mapped_column(
        enum_column_type(IntegrationStatus, constraint_name="status"),
        nullable=False,
        default=IntegrationStatus.INACTIVE,
    )
    # Non-secret configuration only; secrets belong in a dedicated secret manager.
    config: Mapped[dict[str, object]] = mapped_column(JSONType, default=dict, nullable=False)
    secret_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
