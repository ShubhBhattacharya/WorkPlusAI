"""Harden runtime role privileges, PUBLIC schema ACLs, and audit_logs immutability.

Revision ID: 0003_runtime_privileges
Revises: 0002_task_updates_status_checks
Create Date: 2026-12-22

Closes: F-02, F-05, F-06, F-23, and privilege half of F-01.
"""

from __future__ import annotations

import os
from collections.abc import Sequence

from alembic import op
from sqlalchemy import text

from app.database.roles import build_runtime_role_grants_sql, validate_role_name

revision: str = "0003_runtime_privileges"
down_revision: str | Sequence[str] | None = "0002_task_updates_status_checks"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_AUDIT_TRIGGER_FN = "prevent_audit_log_mutation"
_AUDIT_TRIGGER_NAME = "trg_audit_logs_immutable"


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    # 1. Defense-in-depth trigger preventing UPDATE/DELETE on audit_logs.
    op.execute(
        f"""
        CREATE OR REPLACE FUNCTION {_AUDIT_TRIGGER_FN}()
        RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = public, pg_temp
        AS $$
        BEGIN
            RAISE EXCEPTION 'audit_logs rows are append-only and cannot be modified or deleted'
                USING ERRCODE = '42501';
        END;
        $$;
        """
    )
    op.execute(f"REVOKE ALL ON FUNCTION {_AUDIT_TRIGGER_FN}() FROM PUBLIC;")
    op.execute(f"DROP TRIGGER IF EXISTS {_AUDIT_TRIGGER_NAME} ON audit_logs;")
    op.execute(
        f"""
        CREATE TRIGGER {_AUDIT_TRIGGER_NAME}
        BEFORE UPDATE OR DELETE ON audit_logs
        FOR EACH ROW
        EXECUTE FUNCTION {_AUDIT_TRIGGER_FN}();
        """
    )

    # 2. Schema hardening (applies even if runtime role does not yet exist).
    op.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC;")
    op.execute("REVOKE USAGE ON SCHEMA public FROM PUBLIC;")

    # 3. Apply explicit least-privilege allow-list to runtime role when present.
    # Avoid executing live role queries during Alembic offline (`--sql`) mode.
    runtime_role = validate_role_name(os.environ.get("RUNTIME_DB_USER", "workplus_app"))
    if op.get_context().as_sql:
        for stmt in build_runtime_role_grants_sql(runtime_role):
            op.execute(stmt)
    else:
        role_exists = (
            bind.execute(
                text("SELECT 1 FROM pg_roles WHERE rolname = :role"),
                {"role": runtime_role},
            ).scalar()
            is not None
        )
        owner_role_raw = bind.execute(text("SELECT current_user")).scalar()
        owner_role = validate_role_name(str(owner_role_raw)) if owner_role_raw else None
        if role_exists:
            for stmt in build_runtime_role_grants_sql(runtime_role, owner_role=owner_role):
                op.execute(stmt)


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    op.execute(f"DROP TRIGGER IF EXISTS {_AUDIT_TRIGGER_NAME} ON audit_logs;")
    op.execute(f"DROP FUNCTION IF EXISTS {_AUDIT_TRIGGER_FN}();")

    # Restore previous Phase 2A baseline grants on runtime role if it exists
    # so downgrade to 0002 remains clean and reversible in disposable DB tests.
    runtime_role = validate_role_name(os.environ.get("RUNTIME_DB_USER", "workplus_app"))
    if not op.get_context().as_sql:
        role_exists = (
            bind.execute(
                text("SELECT 1 FROM pg_roles WHERE rolname = :role"),
                {"role": runtime_role},
            ).scalar()
            is not None
        )
        if role_exists:
            op.execute(f"GRANT USAGE ON SCHEMA public TO {runtime_role};")
            op.execute(
                f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public "
                f"TO {runtime_role};"
            )
            op.execute(f"REVOKE ALL ON TABLE alembic_version FROM {runtime_role};")
