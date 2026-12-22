"""PostgreSQL runtime role provisioning and explicit least-privilege allow-list.

Security model:
- Migrations and schema DDL execute as the table-owner role (`MIGRATION_DATABASE_URL`).
- Application runtime connects as a dedicated NON-SUPERUSER, non-BYPASSRLS,
  non-table-owner role (`workplus_app`).
- No `GRANT ... ON ALL TABLES` is permitted. Every table and column privilege
  is declared explicitly below and enforced by migration `0003_runtime_privileges`.
"""

from __future__ import annotations

import re

_ROLE_NAME_RE = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")

# Non-secret user columns readable by the runtime role (`password_hash` EXCLUDED).
USERS_READABLE_COLUMNS: tuple[str, ...] = (
    "id",
    "email",
    "full_name",
    "is_active",
    "created_at",
    "updated_at",
    "profile_metadata",
)

# Profile-only user columns writable by the runtime role.
USERS_UPDATABLE_COLUMNS: tuple[str, ...] = (
    "full_name",
    "profile_metadata",
    "updated_at",
)

# Read-only root table for runtime role (bootstrap/deletion restricted to owner).
RUNTIME_SELECT_ONLY_TABLES: tuple[str, ...] = (
    "organizations",
)

# Append-only compliance/audit tables (no UPDATE, DELETE, or TRUNCATE).
RUNTIME_APPEND_ONLY_TABLES: tuple[str, ...] = (
    "audit_logs",
    "approvals",
)

# Tenant-owned tables protected by ENABLE + FORCE ROW LEVEL SECURITY where the
# runtime role performs normal CRUD.
RUNTIME_CRUD_TABLES: tuple[str, ...] = (
    "memberships",
    "departments",
    "projects",
    "tasks",
    "task_updates",
    "daily_reports",
    "ai_analyses",
    "recommendations",
    "notifications",
    "website_scans",
    "scan_findings",
    "integrations",
)

# Tables explicitly inaccessible to the runtime role.
RUNTIME_DENIED_TABLES: tuple[str, ...] = (
    "alembic_version",
)


def validate_role_name(role_name: str) -> str:
    if not _ROLE_NAME_RE.match(role_name):
        raise ValueError(f"Invalid PostgreSQL role name: {role_name!r}")
    return role_name


def build_runtime_role_grants_sql(
    role_name: str = "workplus_app",
    *,
    owner_role: str | None = None,
) -> list[str]:
    """Return explicit least-privilege SQL grants for the runtime role."""
    role = validate_role_name(role_name)
    statements: list[str] = [
        # Schema hygiene: prevent arbitrary object creation or unauthenticated schema usage.
        "REVOKE CREATE ON SCHEMA public FROM PUBLIC;",
        "REVOKE USAGE ON SCHEMA public FROM PUBLIC;",
        f"REVOKE ALL ON SCHEMA public FROM {role};",
        f"GRANT USAGE ON SCHEMA public TO {role};",
        # Reset existing privileges before applying exact allow-list.
        f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {role};",
        f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM {role};",
        f"REVOKE ALL ON ALL FUNCTIONS IN SCHEMA public FROM {role};",
    ]

    if owner_role is not None:
        owner = validate_role_name(owner_role)
        statements.extend([
            f"ALTER DEFAULT PRIVILEGES FOR ROLE {owner} IN SCHEMA public "
            f"REVOKE ALL ON TABLES FROM PUBLIC, {role};",
            f"ALTER DEFAULT PRIVILEGES FOR ROLE {owner} IN SCHEMA public "
            f"REVOKE ALL ON SEQUENCES FROM PUBLIC, {role};",
            f"ALTER DEFAULT PRIVILEGES FOR ROLE {owner} IN SCHEMA public "
            f"REVOKE ALL ON FUNCTIONS FROM PUBLIC, {role};",
        ])

    for table in RUNTIME_SELECT_ONLY_TABLES:
        statements.append(f"GRANT SELECT ON TABLE {table} TO {role};")

    read_cols = ", ".join(USERS_READABLE_COLUMNS)
    update_cols = ", ".join(USERS_UPDATABLE_COLUMNS)
    statements.append(f"GRANT SELECT ({read_cols}) ON TABLE users TO {role};")
    statements.append(f"GRANT UPDATE ({update_cols}) ON TABLE users TO {role};")

    for table in RUNTIME_APPEND_ONLY_TABLES:
        statements.append(f"GRANT SELECT, INSERT ON TABLE {table} TO {role};")

    for table in RUNTIME_CRUD_TABLES:
        statements.append(f"GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE {table} TO {role};")

    for table in RUNTIME_DENIED_TABLES:
        statements.append(f"REVOKE ALL ON TABLE {table} FROM {role};")

    return statements
