"""SQLAlchemy ORM model registry for metadata discovery and Alembic."""

from app.database.base import Base
from app.models.intelligence import AiAnalysis, Approval, Recommendation
from app.models.organization import Membership, Organization, User
from app.models.platform import (
    AuditLog,
    Integration,
    Notification,
    ScanFinding,
    WebsiteScan,
)
from app.models.work import Department, DailyReport, Project, Task, TaskUpdate

__all__ = [
    "Base",
    "Organization",
    "User",
    "Membership",
    "Department",
    "Project",
    "Task",
    "TaskUpdate",
    "DailyReport",
    "AiAnalysis",
    "Recommendation",
    "Approval",
    "Notification",
    "AuditLog",
    "WebsiteScan",
    "ScanFinding",
    "Integration",
]
