"""Tenant-scoped repositories for departments, projects, tasks, and daily reports."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from app.models.work import DailyReport, Department, Project, Task, TaskUpdate
from app.repositories.base import TenantScopedRepository


class DepartmentRepository(TenantScopedRepository[Department]):
    model = Department


class ProjectRepository(TenantScopedRepository[Project]):
    model = Project


class TaskRepository(TenantScopedRepository[Task]):
    model = Task

    def list_by_project(self, project_id: UUID) -> list[Task]:
        stmt = select(Task).where(
            Task.organization_id == self.context.organization_id,
            Task.project_id == project_id,
        )
        return list(self.session.execute(stmt).scalars().all())


class TaskUpdateRepository(TenantScopedRepository[TaskUpdate]):
    model = TaskUpdate

    def list_by_task(self, task_id: UUID) -> list[TaskUpdate]:
        stmt = select(TaskUpdate).where(
            TaskUpdate.organization_id == self.context.organization_id,
            TaskUpdate.task_id == task_id,
        )
        return list(self.session.execute(stmt).scalars().all())


class DailyReportRepository(TenantScopedRepository[DailyReport]):
    model = DailyReport

    def list_by_user(self, user_id: UUID) -> list[DailyReport]:
        stmt = select(DailyReport).where(
            DailyReport.organization_id == self.context.organization_id,
            DailyReport.user_id == user_id,
        )
        return list(self.session.execute(stmt).scalars().all())
