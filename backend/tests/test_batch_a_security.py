"""Batch A (R1-R3) live PostgreSQL 16 security verification tests.

Runs strictly against real PostgreSQL 16 using the non-superuser `workplus_app`
runtime role. Never substitutes SQLite or mocks. Asserts exact PostgreSQL
SQLSTATE codes (`42501` insufficient_privilege, `23503` foreign_key_violation).
"""

from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError, IntegrityError, ProgrammingError
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.enums import (
    AnalysisScope,
    AnalysisStatus,
    AnalysisTriggerType,
    ApprovalDecision,
    ApprovalMode,
    MembershipStatus,
    ProjectStatus,
    RecommendationStatus,
    ScanStatus,
    UserRole,
)
from app.database.roles import (
    RUNTIME_APPEND_ONLY_TABLES,
    RUNTIME_CRUD_TABLES,
    RUNTIME_DENIED_TABLES,
    RUNTIME_SELECT_ONLY_TABLES,
    USERS_READABLE_COLUMNS,
    USERS_UPDATABLE_COLUMNS,
)
from app.models.intelligence import AiAnalysis, Recommendation
from app.models.organization import Membership, Organization, User
from app.models.platform import AuditLog, WebsiteScan
from app.models.work import Department, Project, Task


def _set_org(conn: object, org_id: UUID) -> None:
    conn.execute(  # type: ignore[attr-defined]
        text("SELECT set_config('app.current_organization_id', :org_id, true)"),
        {"org_id": str(org_id)},
    )


def _sqlstate(exc: BaseException) -> str | None:
    orig = getattr(exc, "orig", None)
    return getattr(orig, "sqlstate", None)


def _pg_settings() -> Settings:
    settings = Settings()
    if (
        not settings.is_database_configured
        or not settings.is_migration_database_configured
        or settings.database_backend != "postgresql"
    ):
        pytest.skip("Requires live PostgreSQL 16 MIGRATION_DATABASE_URL and DATABASE_URL.")
    return settings


@pytest.fixture(scope="module")
def owner_engine() -> Generator[Engine, None, None]:
    settings = _pg_settings()
    assert settings.MIGRATION_DATABASE_URL is not None
    engine = create_engine(settings.MIGRATION_DATABASE_URL, future=True, pool_pre_ping=True)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def app_engine() -> Generator[Engine, None, None]:
    settings = _pg_settings()
    assert settings.DATABASE_URL is not None
    engine = create_engine(settings.DATABASE_URL, future=True, pool_pre_ping=True, pool_size=2, max_overflow=0)
    yield engine
    engine.dispose()


@pytest.fixture()
def multi_tenant_data(owner_engine: Engine) -> Generator[dict[str, UUID], None, None]:
    """Seed org A, org B, u_a_only, u_b_only, and u_multi (active in both orgs)."""
    suffix = uuid4().hex[:8]
    SessionLocal = sessionmaker(bind=owner_engine, expire_on_commit=False)

    with SessionLocal() as s:
        org_a = Organization(name=f"BatchA Org A {suffix}", slug=f"ba-org-a-{suffix}")
        org_b = Organization(name=f"BatchA Org B {suffix}", slug=f"ba-org-b-{suffix}")
        u_a = User(email=f"a-{suffix}@example.com", full_name="Only Alpha", password_hash="SENTINEL_HASH_A")
        u_b = User(email=f"b-{suffix}@example.com", full_name="Only Beta", password_hash="SENTINEL_HASH_B")
        u_multi = User(email=f"m-{suffix}@example.com", full_name="Multi User", password_hash="SENTINEL_HASH_M")
        s.add_all([org_a, org_b, u_a, u_b, u_multi])
        s.flush()

        s.add_all([
            Membership(organization_id=org_a.id, user_id=u_a.id, role=UserRole.OWNER, status=MembershipStatus.ACTIVE),
            Membership(organization_id=org_b.id, user_id=u_b.id, role=UserRole.OWNER, status=MembershipStatus.ACTIVE),
            Membership(organization_id=org_a.id, user_id=u_multi.id, role=UserRole.EMPLOYEE, status=MembershipStatus.ACTIVE),
            Membership(organization_id=org_b.id, user_id=u_multi.id, role=UserRole.MANAGER, status=MembershipStatus.ACTIVE),
        ])
        dept_a = Department(organization_id=org_a.id, name="Dept A")
        dept_b = Department(organization_id=org_b.id, name="Dept B")
        s.add_all([dept_a, dept_b])
        s.flush()

        proj_a = Project(organization_id=org_a.id, name="Proj A", department_id=dept_a.id, status=ProjectStatus.ACTIVE)
        proj_b = Project(organization_id=org_b.id, name="Proj B", department_id=dept_b.id, status=ProjectStatus.ACTIVE)
        s.add_all([proj_a, proj_b])
        s.flush()

        task_a = Task(organization_id=org_a.id, project_id=proj_a.id, assignee_user_id=u_a.id, title="Task A")
        task_b = Task(organization_id=org_b.id, project_id=proj_b.id, assignee_user_id=u_b.id, title="Task B")
        ana_a = AiAnalysis(
            organization_id=org_a.id, scope=AnalysisScope.PROJECT, trigger_type=AnalysisTriggerType.MANUAL,
            status=AnalysisStatus.COMPLETED, project_id=proj_a.id, analysis_date=date(2026, 12, 22),
        )
        ana_b = AiAnalysis(
            organization_id=org_b.id, scope=AnalysisScope.PROJECT, trigger_type=AnalysisTriggerType.MANUAL,
            status=AnalysisStatus.COMPLETED, project_id=proj_b.id, analysis_date=date(2026, 12, 22),
        )
        scan_b = WebsiteScan(
            organization_id=org_b.id, project_id=proj_b.id, target_url="https://beta.example",
            authorization_confirmed=True, status=ScanStatus.COMPLETED,
        )
        audit_a = AuditLog(
            organization_id=org_a.id, actor_user_id=u_a.id, action="batch_a.seed",
            resource_type="organization", resource_id=org_a.id,
        )
        s.add_all([task_a, task_b, ana_a, ana_b, scan_b, audit_a])
        s.flush()

        rec_b = Recommendation(
            organization_id=org_b.id, analysis_id=ana_b.id, project_id=proj_b.id,
            title="Beta Rec", reasoning="Beta only", status=RecommendationStatus.SUGGESTED,
        )
        s.add(rec_b)
        s.commit()

        ids = {
            "org_a": org_a.id,
            "org_b": org_b.id,
            "u_a": u_a.id,
            "u_b": u_b.id,
            "u_multi": u_multi.id,
            "dept_a": dept_a.id,
            "dept_b": dept_b.id,
            "proj_a": proj_a.id,
            "proj_b": proj_b.id,
            "task_a": task_a.id,
            "task_b": task_b.id,
            "ana_a": ana_a.id,
            "ana_b": ana_b.id,
            "rec_b": rec_b.id,
            "scan_b": scan_b.id,
            "audit_a": audit_a.id,
        }

    try:
        yield ids
    finally:
        with SessionLocal() as cleanup:
            cleanup.execute(text("ALTER TABLE audit_logs DISABLE TRIGGER trg_audit_logs_immutable"))
            try:
                for oid in (ids["org_a"], ids["org_b"]):
                    cleanup.execute(text("DELETE FROM audit_logs WHERE organization_id = :id"), {"id": oid})
                    cleanup.execute(text("DELETE FROM organizations WHERE id = :id"), {"id": oid})
                for uid in (ids["u_a"], ids["u_b"], ids["u_multi"]):
                    cleanup.execute(text("DELETE FROM users WHERE id = :id"), {"id": uid})
                cleanup.commit()
            finally:
                cleanup.execute(text("ALTER TABLE audit_logs ENABLE TRIGGER trg_audit_logs_immutable"))
                cleanup.commit()


@pytest.mark.postgres
def test_r1_runtime_privilege_allow_list_exact(owner_engine: Engine) -> None:
    """Verify exact table, column, schema, and PUBLIC privileges via PG catalog functions."""
    with owner_engine.connect() as conn:
        # PUBLIC must not hold CREATE or USAGE on schema public.
        assert conn.execute(text("SELECT has_schema_privilege('public', 'public', 'CREATE')")).scalar() is False
        assert conn.execute(text("SELECT has_schema_privilege('public', 'public', 'USAGE')")).scalar() is False
        assert conn.execute(text("SELECT has_schema_privilege('workplus_app', 'public', 'USAGE')")).scalar() is True
        assert conn.execute(text("SELECT has_schema_privilege('workplus_app', 'public', 'CREATE')")).scalar() is False

        # Denied tables.
        for tbl in RUNTIME_DENIED_TABLES:
            for priv in ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE"):
                assert conn.execute(
                    text("SELECT has_table_privilege('workplus_app', :t, :p)"), {"t": tbl, "p": priv}
                ).scalar() is False, f"workplus_app should not have {priv} on {tbl}"

        # Select-only tables (`organizations`).
        for tbl in RUNTIME_SELECT_ONLY_TABLES:
            assert conn.execute(text("SELECT has_table_privilege('workplus_app', :t, 'SELECT')"), {"t": tbl}).scalar() is True
            for priv in ("INSERT", "UPDATE", "DELETE", "TRUNCATE"):
                assert conn.execute(
                    text("SELECT has_table_privilege('workplus_app', :t, :p)"), {"t": tbl, "p": priv}
                ).scalar() is False, f"workplus_app should not have {priv} on {tbl}"

        # Append-only tables (`audit_logs`, `approvals`).
        for tbl in RUNTIME_APPEND_ONLY_TABLES:
            for priv in ("SELECT", "INSERT"):
                assert conn.execute(text("SELECT has_table_privilege('workplus_app', :t, :p)"), {"t": tbl, "p": priv}).scalar() is True
            for priv in ("UPDATE", "DELETE", "TRUNCATE"):
                assert conn.execute(
                    text("SELECT has_table_privilege('workplus_app', :t, :p)"), {"t": tbl, "p": priv}
                ).scalar() is False, f"workplus_app should not have {priv} on {tbl}"

        # Normal CRUD tenant tables (no TRUNCATE).
        for tbl in RUNTIME_CRUD_TABLES:
            for priv in ("SELECT", "INSERT", "UPDATE", "DELETE"):
                assert conn.execute(text("SELECT has_table_privilege('workplus_app', :t, :p)"), {"t": tbl, "p": priv}).scalar() is True
            assert conn.execute(text("SELECT has_table_privilege('workplus_app', :t, 'TRUNCATE')"), {"t": tbl}).scalar() is False

        # Column-level privileges on `users`.
        assert conn.execute(text("SELECT has_table_privilege('workplus_app', 'users', 'SELECT')")).scalar() is False
        assert conn.execute(text("SELECT has_table_privilege('workplus_app', 'users', 'INSERT')")).scalar() is False
        assert conn.execute(text("SELECT has_table_privilege('workplus_app', 'users', 'DELETE')")).scalar() is False
        assert conn.execute(text("SELECT has_table_privilege('workplus_app', 'users', 'TRUNCATE')")).scalar() is False
        assert conn.execute(text("SELECT has_column_privilege('workplus_app', 'users', 'password_hash', 'SELECT')")).scalar() is False
        assert conn.execute(text("SELECT has_column_privilege('workplus_app', 'users', 'password_hash', 'UPDATE')")).scalar() is False
        assert conn.execute(text("SELECT has_column_privilege('workplus_app', 'users', 'email', 'UPDATE')")).scalar() is False
        assert conn.execute(text("SELECT has_column_privilege('workplus_app', 'users', 'is_active', 'UPDATE')")).scalar() is False

        for col in USERS_READABLE_COLUMNS:
            assert conn.execute(
                text("SELECT has_column_privilege('workplus_app', 'users', :c, 'SELECT')"), {"c": col}
            ).scalar() is True, f"Expected SELECT on users.{col}"
        for col in USERS_UPDATABLE_COLUMNS:
            assert conn.execute(
                text("SELECT has_column_privilege('workplus_app', 'users', :c, 'UPDATE')"), {"c": col}
            ).scalar() is True, f"Expected UPDATE on users.{col}"


@pytest.mark.postgres
def test_r1_reg_f02_audit_logs_append_only_and_trigger(
    app_engine: Engine,
    owner_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    org_a = multi_tenant_data["org_a"]
    audit_a = multi_tenant_data["audit_a"]

    # Runtime role blocked by privileges (SQLSTATE 42501).
    for sql_stmt in (
        "UPDATE audit_logs SET action = 'tampered' WHERE id = :id",
        "DELETE FROM audit_logs WHERE id = :id",
        "TRUNCATE TABLE audit_logs",
    ):
        with pytest.raises(ProgrammingError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(text(sql_stmt), {"id": audit_a})
        assert _sqlstate(exc.value) == "42501"

    # Owner role ALSO blocked by defense-in-depth trigger (SQLSTATE 42501).
    for sql_stmt in (
        "UPDATE audit_logs SET action = 'owner_tampered' WHERE id = :id",
        "DELETE FROM audit_logs WHERE id = :id",
    ):
        with pytest.raises(ProgrammingError) as exc:
            with owner_engine.begin() as conn:
                conn.execute(text(sql_stmt), {"id": audit_a})
        assert _sqlstate(exc.value) == "42501"

    # Runtime INSERT still succeeds.
    with app_engine.begin() as conn:
        _set_org(conn, org_a)
        conn.execute(
            text(
                "INSERT INTO audit_logs (id, organization_id, actor_user_id, action, resource_type, details) "
                "VALUES (:id, :o, :u, 'test.allowed_insert', 'project', '{}'::jsonb)"
            ),
            {"id": uuid4(), "o": org_a, "u": multi_tenant_data["u_a"]},
        )


@pytest.mark.postgres
def test_r1_reg_f05_organizations_readonly_for_runtime(
    app_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    org_a = multi_tenant_data["org_a"]

    for stmt, params in (
        ("DELETE FROM organizations WHERE id = :id", {"id": org_a}),
        ("UPDATE organizations SET name = 'Hacked' WHERE id = :id", {"id": org_a}),
        (
            "INSERT INTO organizations (id, name, slug, is_active, settings) "
            "VALUES (:id, 'Rogue', :slug, true, '{}'::jsonb)",
            {"id": uuid4(), "slug": f"rogue-{uuid4().hex[:8]}"},
        ),
    ):
        with pytest.raises(ProgrammingError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(text(stmt), params)
        assert _sqlstate(exc.value) == "42501"

    # Runtime SELECT on own organization still succeeds.
    with app_engine.begin() as conn:
        _set_org(conn, org_a)
        rows = conn.execute(text("SELECT id FROM organizations")).scalars().all()
        assert rows == [org_a]


@pytest.mark.postgres
def test_r1_reg_f06_password_hash_unreadable_with_and_without_context(
    app_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    # No tenant context.
    with pytest.raises(ProgrammingError) as exc1:
        with app_engine.connect() as conn:
            conn.execute(text("SELECT password_hash FROM users"))
    assert _sqlstate(exc1.value) == "42501"

    # With Org A context.
    with pytest.raises(ProgrammingError) as exc2:
        with app_engine.begin() as conn:
            _set_org(conn, multi_tenant_data["org_a"])
            conn.execute(text("SELECT password_hash FROM users"))
    assert _sqlstate(exc2.value) == "42501"


@pytest.mark.postgres
def test_r2_reg_f01_users_rls_and_multi_org_isolation(
    app_engine: Engine,
    owner_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    org_a = multi_tenant_data["org_a"]
    org_b = multi_tenant_data["org_b"]
    u_a = multi_tenant_data["u_a"]
    u_b = multi_tenant_data["u_b"]
    u_multi = multi_tenant_data["u_multi"]

    # RLS is enabled and forced on `users`.
    with owner_engine.connect() as conn:
        rls_row = conn.execute(
            text("SELECT relrowsecurity, relforcerowsecurity FROM pg_class WHERE relname = 'users'")
        ).one()
        assert rls_row.relrowsecurity is True
        assert rls_row.relforcerowsecurity is True

    # Missing context sees 0 users (no recursion error).
    with app_engine.connect() as conn:
        assert conn.execute(text("SELECT id FROM users")).all() == []

    # Org A sees u_a and u_multi only (NOT u_b).
    with app_engine.begin() as conn:
        _set_org(conn, org_a)
        visible_a = set(
            conn.execute(
                text(
                    "SELECT u.id FROM users u "
                    "JOIN memberships m ON m.user_id = u.id"
                )
            ).scalars().all()
        )
        assert visible_a == {u_a, u_multi}

        # Legitimate profile UPDATE on in-tenant user works.
        upd_ok = conn.execute(
            text("UPDATE users SET full_name = 'Updated Alpha' WHERE id = :id"),
            {"id": u_a},
        )
        assert upd_ok.rowcount == 1

        # Cross-tenant profile UPDATE affects 0 rows.
        upd_b = conn.execute(
            text("UPDATE users SET full_name = 'Hijacked Beta' WHERE id = :id"),
            {"id": u_b},
        )
        assert upd_b.rowcount == 0

    # Org B sees u_b and u_multi only (NOT u_a).
    with app_engine.begin() as conn:
        _set_org(conn, org_b)
        visible_b = set(conn.execute(text("SELECT id FROM users")).scalars().all())
        assert visible_b == {u_b, u_multi}

    # REG-F01-1 / REG-F01-2 / REG-F01-3: privileged writes & DELETE blocked with 42501.
    for stmt, params in (
        ("UPDATE users SET password_hash = 'ATTACKER' WHERE id = :u", {"u": u_b}),
        ("UPDATE users SET email = 'hacked@example.com' WHERE id = :u", {"u": u_b}),
        ("DELETE FROM users WHERE id = :u", {"u": u_b}),
    ):
        with pytest.raises(ProgrammingError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(text(stmt), params)
        assert _sqlstate(exc.value) == "42501"

    # Confirm u_b's hash and membership untouched via owner.
    with owner_engine.connect() as conn:
        stored_hash = conn.execute(text("SELECT password_hash FROM users WHERE id = :u"), {"u": u_b}).scalar()
        assert stored_hash == "SENTINEL_HASH_B"
        b_mem = conn.execute(text("SELECT count(*) FROM memberships WHERE user_id = :u"), {"u": u_b}).scalar()
        assert b_mem == 1


@pytest.mark.postgres
def test_r3_reg_f03_composite_fks_reject_cross_tenant_references(
    app_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    org_a = multi_tenant_data["org_a"]
    u_b = multi_tenant_data["u_b"]
    dept_b = multi_tenant_data["dept_b"]
    proj_b = multi_tenant_data["proj_b"]
    task_b = multi_tenant_data["task_b"]
    rec_b = multi_tenant_data["rec_b"]
    scan_b = multi_tenant_data["scan_b"]

    cases = [
        # REG-F03-1: task -> foreign project
        (
            "INSERT INTO tasks (id, organization_id, project_id, title, status, priority) "
            "VALUES (:id, :o, :ref, 'Cross Proj', 'todo', 'medium')",
            {"id": uuid4(), "o": org_a, "ref": proj_b},
        ),
        # REG-F03-2: task -> non-member user
        (
            "INSERT INTO tasks (id, organization_id, assignee_user_id, title, status, priority) "
            "VALUES (:id, :o, :ref, 'Cross User', 'todo', 'medium')",
            {"id": uuid4(), "o": org_a, "ref": u_b},
        ),
        # REG-F03-3: daily_report -> non-member user
        (
            "INSERT INTO daily_reports (id, organization_id, user_id, report_date, source_type, status, completed_work, pending_work) "
            "VALUES (:id, :o, :ref, '2026-12-22', 'form', 'submitted', 'done', 'next')",
            {"id": uuid4(), "o": org_a, "ref": u_b},
        ),
        # project -> foreign department
        (
            "INSERT INTO projects (id, organization_id, department_id, name, status) "
            "VALUES (:id, :o, :ref, 'Cross Dept Proj', 'planned')",
            {"id": uuid4(), "o": org_a, "ref": dept_b},
        ),
        # task_update -> foreign task
        (
            "INSERT INTO task_updates (id, organization_id, task_id, comment) "
            "VALUES (:id, :o, :ref, 'Cross Task Update')",
            {"id": uuid4(), "o": org_a, "ref": task_b},
        ),
        # approval -> foreign recommendation
        (
            "INSERT INTO approvals (id, organization_id, recommendation_id, decision, approval_mode, decided_at) "
            "VALUES (:id, :o, :ref, 'approved', 'individual', :now)",
            {"id": uuid4(), "o": org_a, "ref": rec_b, "now": datetime.now(UTC)},
        ),
        # scan_finding -> foreign scan
        (
            "INSERT INTO scan_findings (id, organization_id, scan_id, category, severity, title, description) "
            "VALUES (:id, :o, :ref, 'hdr', 'low', 'Cross Finding', 'desc')",
            {"id": uuid4(), "o": org_a, "ref": scan_b},
        ),
    ]

    for sql_stmt, params in cases:
        with pytest.raises(IntegrityError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(text(sql_stmt), params)
        assert _sqlstate(exc.value) == "23503", f"Expected 23503 for: {sql_stmt}"


@pytest.mark.postgres
def test_r3_reg_f04_foreign_and_random_ids_fail_identically(
    app_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    org_a = multi_tenant_data["org_a"]
    proj_b = multi_tenant_data["proj_b"]
    u_b = multi_tenant_data["u_b"]

    # Project reference oracle closed.
    proj_errors: list[tuple[type[BaseException], str | None]] = []
    for ref in (proj_b, uuid4()):
        with pytest.raises(DBAPIError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(
                    text(
                        "INSERT INTO tasks (id, organization_id, project_id, title, status, priority) "
                        "VALUES (:id, :o, :p, 'Oracle Probe', 'todo', 'medium')"
                    ),
                    {"id": uuid4(), "o": org_a, "p": ref},
                )
        proj_errors.append((type(exc.value), _sqlstate(exc.value)))
    assert proj_errors[0] == proj_errors[1]
    assert proj_errors[0][1] == "23503"

    # User reference oracle closed.
    user_errors: list[tuple[type[BaseException], str | None]] = []
    for ref in (u_b, uuid4()):
        with pytest.raises(DBAPIError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(
                    text(
                        "INSERT INTO tasks (id, organization_id, assignee_user_id, title, status, priority) "
                        "VALUES (:id, :o, :u, 'User Oracle Probe', 'todo', 'medium')"
                    ),
                    {"id": uuid4(), "o": org_a, "u": ref},
                )
        user_errors.append((type(exc.value), _sqlstate(exc.value)))
    assert user_errors[0] == user_errors[1]
    assert user_errors[0][1] == "23503"


@pytest.mark.postgres
def test_r3_column_specific_on_delete_set_null_preserves_org_id(
    app_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    """Deleting a department clears ONLY projects.department_id, keeping organization_id intact."""
    org_a = multi_tenant_data["org_a"]
    dept_temp_id = uuid4()
    proj_temp_id = uuid4()

    with app_engine.begin() as conn:
        _set_org(conn, org_a)
        conn.execute(
            text("INSERT INTO departments (id, organization_id, name) VALUES (:id, :o, 'Temp Dept')"),
            {"id": dept_temp_id, "o": org_a},
        )
        conn.execute(
            text(
                "INSERT INTO projects (id, organization_id, department_id, name, status) "
                "VALUES (:id, :o, :d, 'Temp Project', 'planned')"
            ),
            {"id": proj_temp_id, "o": org_a, "d": dept_temp_id},
        )
        conn.execute(text("DELETE FROM departments WHERE id = :id"), {"id": dept_temp_id})

        row = conn.execute(
            text("SELECT organization_id, department_id FROM projects WHERE id = :id"),
            {"id": proj_temp_id},
        ).one()
        assert row.organization_id == org_a
        assert row.department_id is None


@pytest.mark.postgres
def test_r1_approvals_append_only_for_runtime(
    app_engine: Engine,
    multi_tenant_data: dict[str, UUID],
) -> None:
    org_a = multi_tenant_data["org_a"]
    rec_id = uuid4()
    approval_id = uuid4()

    with app_engine.begin() as conn:
        _set_org(conn, org_a)
        conn.execute(
            text(
                "INSERT INTO recommendations (id, organization_id, analysis_id, title, reasoning, evidence_refs, suggested_priority, status) "
                "VALUES (:id, :o, :a, 'Rec A', 'Reason', '[]'::jsonb, 'medium', 'suggested')"
            ),
            {"id": rec_id, "o": org_a, "a": multi_tenant_data["ana_a"]},
        )
        conn.execute(
            text(
                "INSERT INTO approvals (id, organization_id, recommendation_id, reviewer_user_id, decision, approval_mode, decided_at) "
                "VALUES (:id, :o, :r, :u, 'approved', 'individual', :now)"
            ),
            {"id": approval_id, "o": org_a, "r": rec_id, "u": multi_tenant_data["u_a"], "now": datetime.now(UTC)},
        )

    for stmt in (
        "UPDATE approvals SET notes = 'tampered' WHERE id = :id",
        "DELETE FROM approvals WHERE id = :id",
        "TRUNCATE TABLE approvals",
    ):
        with pytest.raises(ProgrammingError) as exc:
            with app_engine.begin() as conn:
                _set_org(conn, org_a)
                conn.execute(text(stmt), {"id": approval_id})
        assert _sqlstate(exc.value) == "42501"
