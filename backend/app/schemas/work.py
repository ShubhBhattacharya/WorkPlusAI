"""Pydantic v2 schemas for departments, projects, tasks, updates, and daily reports."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import (
    ProjectStatus,
    ReportSourceType,
    ReportStatus,
    TaskPriority,
    TaskStatus,
)
from app.schemas.common import TimestampedSchema


class DepartmentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    lead_user_id: UUID | None = None


class DepartmentRead(TimestampedSchema):
    organization_id: UUID
    name: str
    description: str | None
    lead_user_id: UUID | None


class ProjectCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=200)
    code: str | None = Field(default=None, max_length=40)
    description: str | None = None
    department_id: UUID | None = None
    manager_user_id: UUID | None = None
    status: ProjectStatus = ProjectStatus.PLANNED
    start_date: date | None = None
    target_end_date: date | None = None


class ProjectRead(TimestampedSchema):
    organization_id: UUID
    name: str
    code: str | None
    description: str | None
    department_id: UUID | None
    manager_user_id: UUID | None
    status: ProjectStatus
    start_date: date | None
    target_end_date: date | None


class TaskCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=2, max_length=250)
    description: str | None = None
    project_id: UUID | None = None
    assignee_user_id: UUID | None = None
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: date | None = None


class TaskRead(TimestampedSchema):
    organization_id: UUID
    project_id: UUID | None
    assignee_user_id: UUID | None
    created_by_user_id: UUID | None
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: date | None


class TaskUpdateCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    task_id: UUID
    new_status: TaskStatus | None = None
    comment: str | None = Field(default=None, max_length=4000)


class DailyReportCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    report_date: date
    project_id: UUID | None = None
    source_type: ReportSourceType = ReportSourceType.FORM
    completed_work: str = Field(min_length=5, max_length=10000)
    pending_work: str = Field(min_length=2, max_length=10000)
    blockers: str | None = Field(default=None, max_length=5000)


class DailyReportRead(TimestampedSchema):
    organization_id: UUID
    user_id: UUID
    project_id: UUID | None
    report_date: date
    source_type: ReportSourceType
    status: ReportStatus
    completed_work: str
    pending_work: str
    blockers: str | None
    submitted_at: datetime | None
