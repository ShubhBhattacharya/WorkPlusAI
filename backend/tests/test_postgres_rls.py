"""Live PostgreSQL RLS, runtime-role, constraint, and pool-leakage integration tests.

These tests execute strictly against a real PostgreSQL instance configured via
`MIGRATION_DATABASE_URL` (table owner) and `DATABASE_URL` (dedicated non-superuser
runtime role `workplus_app`). They are NEVER run against SQLite or mocks.
"""

from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DataError, IntegrityError, ProgrammingError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.enums import (
    AnalysisScope,
    AnalysisStatus,
    AnalysisTriggerType,
    ApprovalDecision,
    ApprovalMode,
    MembershipStatus,
    NotificationType,
    ProjectStatus,
    RecommendationStatus,
    ReportSourceType,
    ScanStatus,
    TaskPriority,
    TaskStatus,
    UserRole,
)
from app.core.tenant import TenantContext
from app.database.rls import ORGANIZATION_ROOT_TABLE, TENANT_OWNED_TABLES
from app.database.session import apply_tenant_context
from app.models.intelligence import AiAnalysis, Approval, Recommendation
from app.models.organization import Membership, Organization, User
from app.models.platform import (
    AuditLog,
    Integration,
    Notification,
    ScanFinding,
    WebsiteScan,
)
from app.models.work import DailyReport, Department, Project, Task, TaskUpdate


def _pg_settings() -> Settings:
    settings = Settings()
    if (
        not settings.is_database_configured
        or not settings.is_migration_database_configured
        or settings.database_backend != "postgresql"
    ):
        pytest.skip(
            "Live PostgreSQL tests skipped: configure MIGRATION_DATABASE_URL and "
            "DATABASE_URL (postgresql+psycopg://) in local .env."
        )
    return settings


@pytest.fixture(scope="module")
def pg_owner_engine() -> Generator[Engine, None, None]:
    settings = _pg_settings()
    assert settings.MIGRATION_DATABASE_URL is not None
    engine = create_engine(settings.MIGRATION_DATABASE_URL, future=True, pool_pre_ping=True)
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - environment dependent
        engine.dispose()
        pytest.skip(f"Live PostgreSQL unreachable: {exc}")
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def pg_runtime_engine() -> Generator[Engine, None, None]:
    settings = _pg_settings()
    assert settings.DATABASE_URL is not None
    engine = create_engine(
        settings.DATABASE_URL,
        future=True,
        pool_pre_ping=True,
        pool_size=2,
        max_overflow=0,
    )
    yield engine
    engine.dispose()


@pytest.fixture()
def pg_seeded_orgs(pg_owner_engine: Engine) -> Generator[dict[str, object], None, None]:
    """Seed two isolated orgs + sample rows via owner role; clean up afterward."""
    suffix = uuid4().hex[:8]
    owner_session_cls = sessionmaker(bind=pg_owner_engine, expire_on_commit=False)

    with owner_session_cls() as session:
        org_a = Organization(name=f"RLS Alpha {suffix}", slug=f"rls-alpha-{suffix}")
        org_b = Organization(name=f"RLS Beta {suffix}", slug=f"rls-beta-{suffix}")
        user_a = User(email=f"alice-{suffix}@alpha.example", full_name="Alice RLS")
        user_b = User(email=f"bob-{suffix}@beta.example", full_name="Bob RLS")
        session.add_all([org_a, org_b, user_a, user_b])
        session.flush()

        mem_a = Membership(
            organization_id=org_a.id,
            user_id=user_a.id,
            role=UserRole.OWNER,
            status=MembershipStatus.ACTIVE,
        )
        mem_b = Membership(
            organization_id=org_b.id,
            user_id=user_b.id,
            role=UserRole.OWNER,
            status=MembershipStatus.ACTIVE,
        )
        dept_a = Department(organization_id=org_a.id, name="Alpha Dept")
        dept_b = Department(organization_id=org_b.id, name="Beta Dept")
        session.add_all([mem_a, mem_b, dept_a, dept_b])
        session.flush()

        proj_a = Project(
            organization_id=org_a.id,
            name="Alpha Proj",
            department_id=dept_a.id,
            status=ProjectStatus.ACTIVE,
        )
        proj_b = Project(
            organization_id=org_b.id,
            name="Beta Proj",
            department_id=dept_b.id,
            status=ProjectStatus.ACTIVE,
        )
        session.add_all([proj_a, proj_b])
        session.flush()

        task_a = Task(
            organization_id=org_a.id,
            project_id=proj_a.id,
            title="Alpha Task",
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.HIGH,
        )
        task_b = Task(
            organization_id=org_b.id,
            project_id=proj_b.id,
            title="Beta Task",
            status=TaskStatus.TODO,
            priority=TaskPriority.LOW,
        )
        session.add_all([task_a, task_b])
        session.flush()

        upd_a = TaskUpdate(
            organization_id=org_a.id,
            task_id=task_a.id,
            previous_status=TaskStatus.TODO,
            new_status=TaskStatus.IN_PROGRESS,
            comment="Alpha update",
        )
        upd_b = TaskUpdate(
            organization_id=org_b.id,
            task_id=task_b.id,
            previous_status=None,
            new_status=TaskStatus.TODO,
            comment="Beta update",
        )
        rep_a = DailyReport(
            organization_id=org_a.id,
            user_id=user_a.id,
            project_id=proj_a.id,
            report_date=date(2026, 12, 22),
            source_type=ReportSourceType.FORM,
            completed_work="Alpha work",
            pending_work="Alpha next",
        )
        rep_b = DailyReport(
            organization_id=org_b.id,
            user_id=user_b.id,
            project_id=proj_b.id,
            report_date=date(2026, 12, 22),
            source_type=ReportSourceType.FORM,
            completed_work="Beta work",
            pending_work="Beta next",
        )
        ana_a = AiAnalysis(
            organization_id=org_a.id,
            scope=AnalysisScope.PROJECT,
            trigger_type=AnalysisTriggerType.MANUAL,
            status=AnalysisStatus.COMPLETED,
            project_id=proj_a.id,
            analysis_date=date(2026, 12, 22),
        )
        ana_b = AiAnalysis(
            organization_id=org_b.id,
            scope=AnalysisScope.PROJECT,
            trigger_type=AnalysisTriggerType.MANUAL,
            status=AnalysisStatus.COMPLETED,
            project_id=proj_b.id,
            analysis_date=date(2026, 12, 22),
        )
        session.add_all([upd_a, upd_b, rep_a, rep_b, ana_a, ana_b])
        session.flush()

        rec_a = Recommendation(
            organization_id=org_a.id,
            analysis_id=ana_a.id,
            title="Alpha Rec",
            reasoning="Alpha evidence",
            status=RecommendationStatus.SUGGESTED,
        )
        rec_b = Recommendation(
            organization_id=org_b.id,
            analysis_id=ana_b.id,
            title="Beta Rec",
            reasoning="Beta evidence",
            status=RecommendationStatus.SUGGESTED,
        )
        session.add_all([rec_a, rec_b])
        session.flush()

        now = datetime.now(UTC)
        session.add_all([
            Approval(
                organization_id=org_a.id,
                recommendation_id=rec_a.id,
                decision=ApprovalDecision.APPROVED,
                approval_mode=ApprovalMode.INDIVIDUAL,
                decided_at=now,
            ),
            Approval(
                organization_id=org_b.id,
                recommendation_id=rec_b.id,
                decision=ApprovalDecision.REJECTED,
                approval_mode=ApprovalMode.INDIVIDUAL,
                decided_at=now,
            ),
            Notification(
                organization_id=org_a.id,
                recipient_user_id=user_a.id,
                notification_type=NotificationType.SYSTEM,
                title="Alpha Notice",
                message="Alpha only",
            ),
            Notification(
                organization_id=org_b.id,
                recipient_user_id=user_b.id,
                notification_type=NotificationType.SYSTEM,
                title="Beta Notice",
                message="Beta only",
            ),
            AuditLog(
                organization_id=org_a.id,
                actor_user_id=user_a.id,
                action="test.alpha",
                resource_type="project",
                resource_id=proj_a.id,
            ),
            AuditLog(
                organization_id=org_b.id,
                actor_user_id=user_b.id,
                action="test.beta",
                resource_type="project",
                resource_id=proj_b.id,
            ),
        ])

        scan_a = WebsiteScan(
            organization_id=org_a.id,
            target_url="https://alpha.example",
            authorization_confirmed=True,
            status=ScanStatus.COMPLETED,
        )
        scan_b = WebsiteScan(
            organization_id=org_b.id,
            target_url="https://beta.example",
            authorization_confirmed=True,
            status=ScanStatus.COMPLETED,
        )
        session.add_all([scan_a, scan_b])
        session.flush()

        session.add_all([
            ScanFinding(
                organization_id=org_a.id,
                scan_id=scan_a.id,
                category="test",
                title="Alpha Finding",
                description="Alpha detail",
            ),
            ScanFinding(
                organization_id=org_b.id,
                scan_id=scan_b.id,
                category="test",
                title="Beta Finding",
                description="Beta detail",
            ),
            Integration(
                organization_id=org_a.id,
                provider_key="alpha-int",
                display_name="Alpha Int",
                category="ai",
            ),
            Integration(
                organization_id=org_b.id,
                provider_key="beta-int",
                display_name="Beta Int",
                category="ai",
            ),
        ])
        session.commit()

        data = {
            "org_a_id": org_a.id,
            "org_b_id": org_b.id,
            "user_a_id": user_a.id,
            "user_b_id": user_b.id,
            "proj_a_id": proj_a.id,
            "proj_b_id": proj_b.id,
            "task_a_id": task_a.id,
            "task_b_id": task_b.id,
        }

    try:
        yield data
    finally:
        with owner_session_cls() as cleanup:
            # `audit_logs` has an unconditional immutability trigger (`42501`).
            # Only the owner teardown in this disposable local test DB temporarily
            # disables the trigger to remove synthetic test fixture rows cleanly.
            cleanup.execute(text("ALTER TABLE audit_logs DISABLE TRIGGER trg_audit_logs_immutable"))
            try:
                for org_id in (data["org_a_id"], data["org_b_id"]):
                    cleanup.execute(text("DELETE FROM audit_logs WHERE organization_id = :id"), {"id": org_id})
                    cleanup.execute(text("DELETE FROM organizations WHERE id = :id"), {"id": org_id})
                for user_id in (data["user_a_id"], data["user_b_id"]):
                    cleanup.execute(text("DELETE FROM users WHERE id = :id"), {"id": user_id})
                cleanup.commit()
            finally:
                cleanup.execute(text("ALTER TABLE audit_logs ENABLE TRIGGER trg_audit_logs_immutable"))
                cleanup.commit()


@pytest.mark.postgres
def test_runtime_role_is_non_privileged_and_not_table_owner(pg_runtime_engine: Engine) -> None:
    with pg_runtime_engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT rolname, rolsuper, rolbypassrls, rolcreaterole, rolcreatedb "
                "FROM pg_roles WHERE rolname = current_user"
            )
        ).one()
        assert row.rolsuper is False
        assert row.rolbypassrls is False
        assert row.rolcreaterole is False
        assert row.rolcreatedb is False

        owned_tables = conn.execute(
            text(
                "SELECT tablename FROM pg_tables "
                "WHERE schemaname = 'public' AND tableowner = current_user"
            )
        ).scalars().all()
        assert owned_tables == []


@pytest.mark.postgres
def test_all_tenant_tables_have_rls_enabled_and_forced(pg_owner_engine: Engine) -> None:
    expected = {ORGANIZATION_ROOT_TABLE, *TENANT_OWNED_TABLES}
    with pg_owner_engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'public' AND c.relname = ANY(:tables)"
            ),
            {"tables": list(expected)},
        ).all()

    by_name = {r.relname: (r.relrowsecurity, r.relforcerowsecurity) for r in rows}
    assert set(by_name.keys()) == expected
    for table_name, (enabled, forced) in by_name.items():
        assert enabled is True, f"RLS not enabled on {table_name}"
        assert forced is True, f"FORCE ROW LEVEL SECURITY not set on {table_name}"


@pytest.mark.postgres
def test_rls_isolates_all_tenant_tables_without_where_clauses(
    pg_runtime_engine: Engine,
    pg_seeded_orgs: dict[str, object],
) -> None:
    org_a_id = pg_seeded_orgs["org_a_id"]
    org_b_id = pg_seeded_orgs["org_b_id"]

    with Session(pg_runtime_engine) as session:
        apply_tenant_context(session, TenantContext(organization_id=org_a_id))  # type: ignore[arg-type]

        org_ids = session.execute(text("SELECT id FROM organizations")).scalars().all()
        assert org_ids == [org_a_id]

        for table in TENANT_OWNED_TABLES:
            rows = session.execute(text(f"SELECT organization_id FROM {table}")).scalars().all()
            assert rows, f"Expected seeded row for Org A in {table}"
            assert all(r == org_a_id for r in rows), f"Cross-tenant leak detected in {table}"

        session.rollback()

    with Session(pg_runtime_engine) as session:
        apply_tenant_context(session, TenantContext(organization_id=org_b_id))  # type: ignore[arg-type]

        org_ids = session.execute(text("SELECT id FROM organizations")).scalars().all()
        assert org_ids == [org_b_id]

        for table in TENANT_OWNED_TABLES:
            rows = session.execute(text(f"SELECT organization_id FROM {table}")).scalars().all()
            assert rows, f"Expected seeded row for Org B in {table}"
            assert all(r == org_b_id for r in rows), f"Cross-tenant leak detected in {table}"


@pytest.mark.postgres
def test_rls_fails_closed_for_missing_empty_and_invalid_context(
    pg_runtime_engine: Engine,
    pg_seeded_orgs: dict[str, object],
) -> None:
    # Missing context -> 0 rows returned even without WHERE clause.
    with pg_runtime_engine.connect() as conn:
        assert conn.execute(text("SELECT id FROM organizations")).all() == []
        assert conn.execute(text("SELECT id FROM projects")).all() == []
        assert conn.execute(text("SELECT id FROM tasks")).all() == []

    # Empty string context -> 0 rows returned.
    with pg_runtime_engine.begin() as conn:
        conn.execute(text("SELECT set_config('app.current_organization_id', '', true)"))
        assert conn.execute(text("SELECT id FROM projects")).all() == []

    # Invalid UUID context -> fails closed with database error (DataError).
    with pytest.raises(DataError):
        with pg_runtime_engine.begin() as conn:
            conn.execute(text("SELECT set_config('app.current_organization_id', 'not-a-uuid', true)"))
            conn.execute(text("SELECT id FROM projects")).all()

    # Cross-tenant write blocked without context.
    with pytest.raises(ProgrammingError):
        with pg_runtime_engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO projects (id, organization_id, name, status) "
                    "VALUES (:id, :org_id, 'Blocked Insert', 'planned')"
                ),
                {"id": uuid4(), "org_id": pg_seeded_orgs["org_a_id"]},
            )


@pytest.mark.postgres
def test_rls_blocks_cross_tenant_insert_update_delete(
    pg_runtime_engine: Engine,
    pg_seeded_orgs: dict[str, object],
) -> None:
    org_a_id = pg_seeded_orgs["org_a_id"]
    org_b_id = pg_seeded_orgs["org_b_id"]
    proj_b_id = pg_seeded_orgs["proj_b_id"]

    # Org A cannot INSERT a row belonging to Org B.
    with pytest.raises(ProgrammingError):
        with pg_runtime_engine.begin() as conn:
            conn.execute(
                text("SELECT set_config('app.current_organization_id', :org_id, true)"),
                {"org_id": str(org_a_id)},
            )
            conn.execute(
                text(
                    "INSERT INTO projects (id, organization_id, name, status) "
                    "VALUES (:id, :org_id, 'Spoofed Org B Project', 'planned')"
                ),
                {"id": uuid4(), "org_id": org_b_id},
            )

    # Org A cannot UPDATE or DELETE Org B's project.
    with pg_runtime_engine.begin() as conn:
        conn.execute(
            text("SELECT set_config('app.current_organization_id', :org_id, true)"),
            {"org_id": str(org_a_id)},
        )
        upd = conn.execute(
            text("UPDATE projects SET name = 'Tampered' WHERE id = :id"),
            {"id": proj_b_id},
        )
        assert upd.rowcount == 0
        deleted = conn.execute(
            text("DELETE FROM projects WHERE id = :id"),
            {"id": proj_b_id},
        )
        assert deleted.rowcount == 0


@pytest.mark.postgres
def test_transaction_rollback_and_pool_reuse_do_not_leak_tenant_context(
    pg_runtime_engine: Engine,
    pg_seeded_orgs: dict[str, object],
) -> None:
    org_a_id = pg_seeded_orgs["org_a_id"]

    # Same pooled connection reused across transactions.
    with pg_runtime_engine.connect() as conn:
        tx1 = conn.begin()
        conn.execute(
            text("SELECT set_config('app.current_organization_id', :org_id, true)"),
            {"org_id": str(org_a_id)},
        )
        assert len(conn.execute(text("SELECT id FROM projects")).all()) == 1
        tx1.rollback()

        tx2 = conn.begin()
        setting_after = conn.execute(
            text("SELECT current_setting('app.current_organization_id', true)")
        ).scalar()
        assert setting_after in (None, "")
        assert conn.execute(text("SELECT id FROM projects")).all() == []
        tx2.rollback()


@pytest.mark.postgres
def test_task_updates_status_check_constraints_enforced_by_postgres(
    pg_runtime_engine: Engine,
    pg_seeded_orgs: dict[str, object],
) -> None:
    org_a_id = pg_seeded_orgs["org_a_id"]
    task_a_id = pg_seeded_orgs["task_a_id"]

    # Valid lowercase statuses + NULL succeed.
    with pg_runtime_engine.begin() as conn:
        conn.execute(
            text("SELECT set_config('app.current_organization_id', :org_id, true)"),
            {"org_id": str(org_a_id)},
        )
        conn.execute(
            text(
                "INSERT INTO task_updates (id, organization_id, task_id, previous_status, new_status, comment) "
                "VALUES (:id, :org_id, :task_id, 'todo', 'completed', 'Valid transition')"
            ),
            {"id": uuid4(), "org_id": org_a_id, "task_id": task_a_id},
        )
        conn.execute(
            text(
                "INSERT INTO task_updates (id, organization_id, task_id, previous_status, new_status, comment) "
                "VALUES (:id, :org_id, :task_id, NULL, NULL, 'Comment only')"
            ),
            {"id": uuid4(), "org_id": org_a_id, "task_id": task_a_id},
        )

    # Invalid previous_status rejected by DB CHECK constraint.
    with pytest.raises(IntegrityError):
        with pg_runtime_engine.begin() as conn:
            conn.execute(
                text("SELECT set_config('app.current_organization_id', :org_id, true)"),
                {"org_id": str(org_a_id)},
            )
            conn.execute(
                text(
                    "INSERT INTO task_updates (id, organization_id, task_id, previous_status, new_status) "
                    "VALUES (:id, :org_id, :task_id, 'INVALID', 'todo')"
                ),
                {"id": uuid4(), "org_id": org_a_id, "task_id": task_a_id},
            )

    # Uppercase member name rejected by DB CHECK constraint (ensures lowercase enum alignment).
    with pytest.raises(IntegrityError):
        with pg_runtime_engine.begin() as conn:
            conn.execute(
                text("SELECT set_config('app.current_organization_id', :org_id, true)"),
                {"org_id": str(org_a_id)},
            )
            conn.execute(
                text(
                    "INSERT INTO task_updates (id, organization_id, task_id, previous_status, new_status) "
                    "VALUES (:id, :org_id, :task_id, 'todo', 'COMPLETED')"
                ),
                {"id": uuid4(), "org_id": org_a_id, "task_id": task_a_id},
            )
