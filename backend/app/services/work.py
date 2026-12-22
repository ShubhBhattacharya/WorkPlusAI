"""Tenant-scoped work management service enforcing cross-entity ownership."""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.enums import TaskPriority, TaskStatus
from app.core.exceptions import TenantAccessError
from app.core.tenant import TenantContext
from app.models.work import Project, Task, TaskUpdate
from app.repositories.organization import MembershipRepository
from app.repositories.work import (
    DepartmentRepository,
    ProjectRepository,
    TaskRepository,
    TaskUpdateRepository,
)


class WorkService:
    """Coordinates project, task, and task update operations within one tenant."""

    def __init__(self, session: Session, context: TenantContext) -> None:
        self.session = session
        self.context = context
        self.departments = DepartmentRepository(session, context)
        self.memberships = MembershipRepository(session, context)
        self.projects = ProjectRepository(session, context)
        self.tasks = TaskRepository(session, context)
        self.task_updates = TaskUpdateRepository(session, context)

    def create_project(
        self,
        *,
        name: str,
        department_id: UUID | None = None,
        code: str | None = None,
        description: str | None = None,
    ) -> Project:
        if department_id is not None:
            dept = self.departments.get_by_id(department_id)
            if dept is None:
                raise TenantAccessError(
                    "Referenced department does not exist in this organization."
                )
        return self.projects.create(
            name=name,
            code=code,
            description=description,
            department_id=department_id,
        )

    def create_task(
        self,
        *,
        title: str,
        project_id: UUID | None = None,
        assignee_user_id: UUID | None = None,
        description: str | None = None,
        priority: TaskPriority = TaskPriority.MEDIUM,
        status: TaskStatus = TaskStatus.TODO,
        due_date: date | None = None,
    ) -> Task:
        if project_id is not None:
            project = self.projects.get_by_id(project_id)
            if project is None:
                raise TenantAccessError(
                    "Referenced project does not exist in this organization."
                )

        if assignee_user_id is not None:
            membership = self.memberships.get_by_user(assignee_user_id)
            if membership is None:
                raise TenantAccessError(
                    "Assignee does not hold a membership in this organization."
                )

        return self.tasks.create(
            title=title,
            description=description,
            project_id=project_id,
            assignee_user_id=assignee_user_id,
            created_by_user_id=self.context.actor_user_id,
            priority=priority,
            status=status,
            due_date=due_date,
        )

    def add_task_update(
        self,
        *,
        task_id: UUID,
        new_status: TaskStatus | None = None,
        comment: str | None = None,
    ) -> TaskUpdate:
        task = self.tasks.get_by_id(task_id)
        if task is None:
            raise TenantAccessError("Referenced task does not exist in this organization.")

        previous_status = task.status
        if new_status is not None:
            task.status = new_status
            self.session.flush()

        return self.task_updates.create(
            task_id=task.id,
            author_user_id=self.context.actor_user_id,
            previous_status=previous_status,
            new_status=new_status,
            comment=comment,
        )
