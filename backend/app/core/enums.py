"""Domain enumerations aligned with PRODUCT_REQUIREMENTS.md and USER_ROLES.md."""

from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    """Organization membership roles defined in USER_ROLES.md."""

    OWNER = "owner"
    ADMIN = "admin"
    MANAGER = "manager"
    TEAM_LEADER = "team_leader"
    EMPLOYEE = "employee"


class MembershipStatus(StrEnum):
    INVITED = "invited"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class ProjectStatus(StrEnum):
    PLANNED = "planned"
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    IN_REVIEW = "in_review"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ReportSourceType(StrEnum):
    FORM = "form"
    AI_CHAT = "ai_chat"


class ReportStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    EDITED = "edited"


class AnalysisScope(StrEnum):
    INDIVIDUAL = "individual"
    TEAM = "team"
    PROJECT = "project"


class AnalysisTriggerType(StrEnum):
    AUTOMATIC = "automatic"
    MANUAL = "manual"


class AnalysisStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ConfidenceLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RecommendationStatus(StrEnum):
    SUGGESTED = "suggested"
    APPROVED = "approved"
    REJECTED = "rejected"
    CONVERTED = "converted"


class ApprovalDecision(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED_AND_APPROVED = "modified_and_approved"


class ApprovalMode(StrEnum):
    INDIVIDUAL = "individual"
    BULK = "bulk"


class NotificationType(StrEnum):
    SYSTEM = "system"
    REPORT_REMINDER = "report_reminder"
    TASK_UPDATE = "task_update"
    APPROVAL_REQUIRED = "approval_required"
    APPROVAL_DECISION = "approval_decision"


class ScanStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class FindingSeverity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IntegrationStatus(StrEnum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    ERROR = "error"
