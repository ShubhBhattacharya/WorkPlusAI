"""Tests for SQLAlchemy metadata completeness, indexes, constraints, and cascades."""

from __future__ import annotations

from datetime import date
from uuid import UUID

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import MembershipStatus, UserRole
from app.database.rls import ORGANIZATION_ROOT_TABLE, TENANT_OWNED_TABLES
from app.models import Base
from app.models.organization import Membership, Organization, User
from app.models.work import Department, Project, Task

EXPECTED_TABLES = {
    "organizations",
    "users",
    "memberships",
    "departments",
    "projects",
    "tasks",
    "task_updates",
    "daily_reports",
    "ai_analyses",
    "recommendations",
    "approvals",
    "notifications",
    "audit_logs",
    "website_scans",
    "scan_findings",
    "integrations",
}


def test_all_16_tables_registered_on_metadata() -> None:
    assert set(Base.metadata.tables.keys()) == EXPECTED_TABLES


def test_all_tenant_owned_tables_have_organization_id_and_rls_coverage() -> None:
    tenant_tables_with_column = {
        name
        for name, table in Base.metadata.tables.items()
        if "organization_id" in table.c
    }
    assert tenant_tables_with_column == set(TENANT_OWNED_TABLES)
    assert ORGANIZATION_ROOT_TABLE == "organizations"
    assert tenant_tables_with_column | {ORGANIZATION_ROOT_TABLE, "users"} == EXPECTED_TABLES


def test_every_foreign_key_column_is_indexed() -> None:
    missing_indexes: list[str] = []
    for table_name, table in Base.metadata.tables.items():
        indexed_cols = {
            col.name
            for idx in table.indexes
            for col in idx.columns
        }
        for fk in table.foreign_keys:
            if fk.parent.name not in indexed_cols:
                missing_indexes.append(f"{table_name}.{fk.parent.name}")
    assert missing_indexes == []


def test_enum_columns_use_lowercase_values_and_unique_names() -> None:
    for table_name, table in Base.metadata.tables.items():
        constraint_names: list[str] = []
        for col in table.columns:
            col_enums = getattr(col.type, "enums", None)
            if col_enums is not None:
                assert all(v == v.lower() for v in col_enums), (
                    f"{table_name}.{col.name} enum stores non-lowercase values: {col_enums}"
                )
        for constraint in table.constraints:
            if constraint.name:
                constraint_names.append(str(constraint.name))
        assert len(constraint_names) == len(set(constraint_names)), (
            f"Duplicate constraint names on {table_name}: {constraint_names}"
        )


def test_every_table_has_uuid_pk_and_timestamps() -> None:
    for table_name, table in Base.metadata.tables.items():
        assert "id" in table.c, f"{table_name} missing id"
        assert "created_at" in table.c, f"{table_name} missing created_at"
        assert "updated_at" in table.c, f"{table_name} missing updated_at"


def test_unique_constraints_and_uuid_generation(db_session: Session) -> None:
    org = Organization(name="Unique Org", slug="unique-org")
    user = User(email="unique@example.com", full_name="Unique User")
    db_session.add_all([org, user])
    db_session.flush()

    assert isinstance(org.id, UUID)
    assert isinstance(user.id, UUID)

    mem1 = Membership(
        organization_id=org.id,
        user_id=user.id,
        role=UserRole.EMPLOYEE,
        status=MembershipStatus.ACTIVE,
    )
    mem2 = Membership(
        organization_id=org.id,
        user_id=user.id,
        role=UserRole.MANAGER,
        status=MembershipStatus.ACTIVE,
    )
    db_session.add(mem1)
    db_session.flush()

    db_session.add(mem2)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_organization_delete_cascades_to_projects_and_tasks(db_session: Session) -> None:
    org = Organization(name="Cascade Org", slug="cascade-org")
    db_session.add(org)
    db_session.flush()

    dept = Department(organization_id=org.id, name="Engineering")
    db_session.add(dept)
    db_session.flush()

    project = Project(
        organization_id=org.id,
        name="Alpha Project",
        department_id=dept.id,
        start_date=date(2026, 12, 1),
    )
    db_session.add(project)
    db_session.flush()

    task = Task(organization_id=org.id, project_id=project.id, title="Setup CI")
    db_session.add(task)
    db_session.commit()

    project_id = project.id
    task_id = task.id

    db_session.delete(org)
    db_session.commit()

    assert db_session.get(Project, project_id) is None
    assert db_session.get(Task, task_id) is None
