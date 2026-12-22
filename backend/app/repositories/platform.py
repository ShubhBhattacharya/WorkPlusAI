"""Tenant-scoped repositories for notifications, audit logs, scans, and integrations."""

from __future__ import annotations

from app.models.platform import (
    AuditLog,
    Integration,
    Notification,
    ScanFinding,
    WebsiteScan,
)
from app.repositories.base import TenantScopedRepository


class NotificationRepository(TenantScopedRepository[Notification]):
    model = Notification


class AuditLogRepository(TenantScopedRepository[AuditLog]):
    model = AuditLog


class WebsiteScanRepository(TenantScopedRepository[WebsiteScan]):
    model = WebsiteScan


class ScanFindingRepository(TenantScopedRepository[ScanFinding]):
    model = ScanFinding


class IntegrationRepository(TenantScopedRepository[Integration]):
    model = Integration
