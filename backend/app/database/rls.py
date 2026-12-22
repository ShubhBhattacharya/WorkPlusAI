"""PostgreSQL Row-Level Security (RLS) policy definitions for WorkPlus AI.

IMPORTANT SECURITY NOTICE (F-07):
- Transaction-local custom GUCs (`app.current_organization_id`) are an
  ISOLATION mechanism, NOT proof of authenticated identity.
- In Phase 2B, authenticated identity and active membership verification will
  derive `TenantContext` on the backend before setting transaction-local GUCs,
  and tenant policies will be hardened further in migration `0008`.
- `users` RLS (migration `0004_users_rls`) uses a single-hop membership lookup
  against `memberships`. Because `memberships_tenant_isolation` inspects ONLY
  `memberships.organization_id`, there is zero policy recursion.
"""

from __future__ import annotations

TENANT_CONTEXT_SETTING = "app.current_organization_id"

# Tables scoped directly by an `organization_id` column.
TENANT_OWNED_TABLES: tuple[str, ...] = (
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
)

# `organizations` isolates rows by comparing `id` instead of `organization_id`.
ORGANIZATION_ROOT_TABLE = "organizations"

# `users` is a global identity table isolated via membership existence.
USERS_TABLE = "users"


def _org_setting_expr() -> str:
    return f"NULLIF(current_setting('{TENANT_CONTEXT_SETTING}', true), '')::uuid"


def build_enable_rls_statements() -> list[str]:
    """Return PostgreSQL DDL enabling and forcing RLS on tenant-root & tenant-owned tables."""
    statements: list[str] = []
    org_expr = _org_setting_expr()

    statements.append(f"ALTER TABLE {ORGANIZATION_ROOT_TABLE} ENABLE ROW LEVEL SECURITY;")
    statements.append(f"ALTER TABLE {ORGANIZATION_ROOT_TABLE} FORCE ROW LEVEL SECURITY;")
    statements.append(
        f"CREATE POLICY {ORGANIZATION_ROOT_TABLE}_tenant_isolation "
        f"ON {ORGANIZATION_ROOT_TABLE} "
        f"USING (id = {org_expr}) "
        f"WITH CHECK (id = {org_expr});"
    )

    for table in TENANT_OWNED_TABLES:
        statements.append(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
        statements.append(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;")
        statements.append(
            f"CREATE POLICY {table}_tenant_isolation "
            f"ON {table} "
            f"USING (organization_id = {org_expr}) "
            f"WITH CHECK (organization_id = {org_expr});"
        )

    return statements


def build_disable_rls_statements() -> list[str]:
    """Return PostgreSQL DDL dropping RLS policies for clean migration downgrade."""
    statements: list[str] = []

    for table in reversed(TENANT_OWNED_TABLES):
        statements.append(f"DROP POLICY IF EXISTS {table}_tenant_isolation ON {table};")
        statements.append(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY;")
        statements.append(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY;")

    statements.append(
        f"DROP POLICY IF EXISTS {ORGANIZATION_ROOT_TABLE}_tenant_isolation "
        f"ON {ORGANIZATION_ROOT_TABLE};"
    )
    statements.append(f"ALTER TABLE {ORGANIZATION_ROOT_TABLE} NO FORCE ROW LEVEL SECURITY;")
    statements.append(f"ALTER TABLE {ORGANIZATION_ROOT_TABLE} DISABLE ROW LEVEL SECURITY;")

    return statements


def build_enable_users_rls_statements() -> list[str]:
    """Return PostgreSQL DDL enabling non-recursive membership-scoped RLS on `users`."""
    org_expr = _org_setting_expr()
    membership_check = (
        "EXISTS ("
        "SELECT 1 FROM memberships m "
        f"WHERE m.user_id = {USERS_TABLE}.id "
        f"AND m.organization_id = {org_expr}"
        ")"
    )
    return [
        f"ALTER TABLE {USERS_TABLE} ENABLE ROW LEVEL SECURITY;",
        f"ALTER TABLE {USERS_TABLE} FORCE ROW LEVEL SECURITY;",
        f"CREATE POLICY users_select_in_tenant ON {USERS_TABLE} "
        f"FOR SELECT USING ({membership_check});",
        f"CREATE POLICY users_update_in_tenant ON {USERS_TABLE} "
        f"FOR UPDATE USING ({membership_check}) WITH CHECK ({membership_check});",
    ]


def build_disable_users_rls_statements() -> list[str]:
    """Return PostgreSQL DDL reverting `users` RLS for clean migration downgrade."""
    return [
        f"DROP POLICY IF EXISTS users_update_in_tenant ON {USERS_TABLE};",
        f"DROP POLICY IF EXISTS users_select_in_tenant ON {USERS_TABLE};",
        f"ALTER TABLE {USERS_TABLE} NO FORCE ROW LEVEL SECURITY;",
        f"ALTER TABLE {USERS_TABLE} DISABLE ROW LEVEL SECURITY;",
    ]
