"""Tests for application-layer tenant isolation and cross-organization access rejection."""

from __future__ import annotations

from datetime import date

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError, TenantAccessError, TenantContextError
from app.core.tenant import TenantContext
from app.database.rls import build_disable_rls_statements, build_enable_rls_statements
from app.models.organization import Organization, User
from app.repositories.organization import OrganizationRepository, UserRepository
from app.repositories.work import ProjectRepository, TaskRepository
from app.services.reporting import ReportingService
from app.services.work import WorkService


def test_cross_organization_reads_return_none_or_empty(
    db_session: Session,
    two_tenants: dict[str, object],
) -> None:
    ctx_a: TenantContext = two_tenants["ctx_a"]  # type: ignore[assignment]
    ctx_b: TenantContext = two_tenants["ctx_b"]  # type: ignore[assignment]
    user_b: User = two_tenants["user_b"]  # type: ignore[assignment]

    project_a = ProjectRepository(db_session, ctx_a).create(name="Secret Alpha Project")
    task_a = TaskRepository(db_session, ctx_a).create(title="Alpha Confidential Task", project_id=project_a.id)
    db_session.commit()

    # Org B cannot read or list Org A's project or task.
    proj_repo_b = ProjectRepository(db_session, ctx_b)
    task_repo_b = TaskRepository(db_session, ctx_b)
    assert proj_repo_b.get_by_id(project_a.id) is None
    assert proj_repo_b.list_all() == []
    assert task_repo_b.get_by_id(task_a.id) is None
    assert task_repo_b.list_all() == []

    with pytest.raises(ResourceNotFoundError):
        proj_repo_b.require_by_id(project_a.id)

    # User scoping through membership blocks reading Org A users from Org B.
    user_a: User = two_tenants["user_a"]  # type: ignore[assignment]
    user_repo = UserRepository(db_session)
    assert user_repo.get_by_id_in_tenant(user_a.id, ctx_b) is None
    assert [u.id for u in user_repo.list_by_tenant(ctx_b)] == [user_b.id]


def test_cross_organization_write_and_delete_rejected(
    db_session: Session,
    two_tenants: dict[str, object],
) -> None:
    org_a: Organization = two_tenants["org_a"]  # type: ignore[assignment]
    ctx_a: TenantContext = two_tenants["ctx_a"]  # type: ignore[assignment]
    ctx_b: TenantContext = two_tenants["ctx_b"]  # type: ignore[assignment]

    project_a = ProjectRepository(db_session, ctx_a).create(name="Alpha Owned")
    db_session.commit()

    proj_repo_b = ProjectRepository(db_session, ctx_b)
    with pytest.raises(TenantAccessError):
        proj_repo_b.create(name="Spoofed Org", organization_id=org_a.id)

    with pytest.raises(TenantAccessError):
        proj_repo_b.delete(project_a)

    org_repo = OrganizationRepository(db_session)
    with pytest.raises(TenantAccessError):
        org_repo.assert_matches_context(org_a.id, ctx_b)


def test_cross_organization_foreign_key_linkage_rejected(
    db_session: Session,
    two_tenants: dict[str, object],
) -> None:
    user_a: User = two_tenants["user_a"]  # type: ignore[assignment]
    user_b: User = two_tenants["user_b"]  # type: ignore[assignment]
    ctx_a: TenantContext = two_tenants["ctx_a"]  # type: ignore[assignment]
    ctx_b: TenantContext = two_tenants["ctx_b"]  # type: ignore[assignment]

    work_a = WorkService(db_session, ctx_a)
    project_a = work_a.create_project(name="Alpha Project")
    task_a = work_a.create_task(title="Alpha Task", project_id=project_a.id, assignee_user_id=user_a.id)
    db_session.commit()

    work_b = WorkService(db_session, ctx_b)
    with pytest.raises(TenantAccessError):
        work_b.create_task(title="Cross-tenant Project Task", project_id=project_a.id)

    with pytest.raises(TenantAccessError):
        work_b.create_task(title="Cross-tenant Assignee Task", assignee_user_id=user_a.id)

    with pytest.raises(TenantAccessError):
        work_b.add_task_update(task_id=task_a.id, comment="Unauthorized cross-tenant update")

    reporting_b = ReportingService(db_session, ctx_b)
    with pytest.raises(TenantAccessError):
        reporting_b.submit_report(
            user_id=user_b.id,
            project_id=project_a.id,
            report_date=date(2026, 12, 22),
            completed_work="Trying to attach report to another org project.",
            pending_work="None",
        )


def test_tenant_context_requires_uuid() -> None:
    with pytest.raises(TenantContextError):
        TenantContext(organization_id="not-a-uuid")  # type: ignore[arg-type]


def test_rls_statements_fail_closed_and_reversible() -> None:
    enable_sql = "\n".join(build_enable_rls_statements())
    disable_sql = "\n".join(build_disable_rls_statements())

    assert "ENABLE ROW LEVEL SECURITY" in enable_sql
    assert "FORCE ROW LEVEL SECURITY" in enable_sql
    assert "NULLIF(current_setting('app.current_organization_id', true), '')::uuid" in enable_sql
    assert "DROP POLICY IF EXISTS" in disable_sql
    assert "DISABLE ROW LEVEL SECURITY" in disable_sql
