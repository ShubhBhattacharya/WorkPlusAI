"""Work management ORM models: departments, projects, tasks, updates, and daily reports."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import (
    Date,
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
    ProjectStatus,
    ReportSourceType,
    ReportStatus,
    TaskPriority,
    TaskStatus,
)
from app.database.base import (
    Base,
    JSONType,
    TenantOwnedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    enum_column_type,
)


class Department(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Organizational department or functional team within a tenant."""

    __tablename__ = "departments"
    __table_args__ = (
        UniqueConstraint("organization_id", "name", name="org_name"),
        UniqueConstraint("organization_id", "id", name="org_id"),
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    lead_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    organization: Mapped[Organization] = relationship(  # type: ignore[name-defined]  # noqa: F821
        back_populates="departments"
    )
    memberships: Mapped[list[Membership]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        back_populates="department",
        foreign_keys="Membership.department_id",
    )
    projects: Mapped[list[Project]] = relationship(back_populates="department")


class Project(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Tenant-scoped project grouping tasks, reports, and AI analyses."""

    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("organization_id", "name", name="org_name"),
        UniqueConstraint("organization_id", "id", name="org_id"),
        Index("ix_projects_org_status", "organization_id", "status"),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str | None] = mapped_column(String(40), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    department_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    manager_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    status: Mapped[ProjectStatus] = mapped_column(
        enum_column_type(ProjectStatus, constraint_name="status"),
        nullable=False,
        default=ProjectStatus.PLANNED,
    )
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    target_end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    organization: Mapped[Organization] = relationship(  # type: ignore[name-defined]  # noqa: F821
        back_populates="projects"
    )
    department: Mapped[Department | None] = relationship(back_populates="projects")
    tasks: Mapped[list[Task]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )


class Task(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Trackable work item belonging to an organization and optionally a project."""

    __tablename__ = "tasks"
    __table_args__ = (
        UniqueConstraint("organization_id", "id", name="org_id"),
        Index("ix_tasks_org_status", "organization_id", "status"),
        Index("ix_tasks_org_assignee", "organization_id", "assignee_user_id"),
    )

    project_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    assignee_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_by_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[TaskStatus] = mapped_column(
        enum_column_type(TaskStatus, constraint_name="status"),
        nullable=False,
        default=TaskStatus.TODO,
    )
    priority: Mapped[TaskPriority] = mapped_column(
        enum_column_type(TaskPriority, constraint_name="priority"),
        nullable=False,
        default=TaskPriority.MEDIUM,
    )
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_recommendation_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("recommendations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    project: Mapped[Project | None] = relationship(back_populates="tasks")
    updates: Mapped[list[TaskUpdate]] = relationship(
        back_populates="task",
        cascade="all, delete-orphan",
    )


class TaskUpdate(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Immutable-style progress or status update log entry for a task."""

    __tablename__ = "task_updates"
    __table_args__ = (
        Index("ix_task_updates_org_task", "organization_id", "task_id"),
    )

    task_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    previous_status: Mapped[TaskStatus | None] = mapped_column(
        enum_column_type(TaskStatus, constraint_name="previous_status"),
        nullable=True,
    )
    new_status: Mapped[TaskStatus | None] = mapped_column(
        enum_column_type(TaskStatus, constraint_name="new_status"),
        nullable=True,
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    task: Mapped[Task] = relationship(back_populates="updates")


class DailyReport(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Structured or AI-chat daily work report submitted by a member."""

    __tablename__ = "daily_reports"
    __table_args__ = (
        UniqueConstraint("organization_id", "user_id", "report_date", name="org_user_date"),
        Index("ix_daily_reports_org_date", "organization_id", "report_date"),
    )

    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    report_date: Mapped[date] = mapped_column(Date, nullable=False)
    source_type: Mapped[ReportSourceType] = mapped_column(
        enum_column_type(ReportSourceType, constraint_name="source_type"),
        nullable=False,
        default=ReportSourceType.FORM,
    )
    status: Mapped[ReportStatus] = mapped_column(
        enum_column_type(ReportStatus, constraint_name="status"),
        nullable=False,
        default=ReportStatus.SUBMITTED,
    )
    completed_work: Mapped[str] = mapped_column(Text, nullable=False)
    pending_work: Mapped[str] = mapped_column(Text, nullable=False)
    blockers: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_chat_transcript: Mapped[dict[str, object] | None] = mapped_column(JSONType, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
