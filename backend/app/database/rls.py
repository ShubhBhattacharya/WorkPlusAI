"""PostgreSQL Row-Level Security (RLS) policy definitions for WorkPlus AI.

IMPORTANT SECURITY NOTICE:
- These DDL statements establish defense-in-depth database policies for
  PostgreSQL. They are NOT production-verified until:
  1. Phase 2B authentication derives TenantContext from verified sessions/tokens.
  2. Application runtime connects using a dedicated NON-SUPERUSER, non-BYPASSRLS
     PostgreSQL role (distinct from the migration owner role).
  3. Integration tests execute against a live PostgreSQL instance proving
     cross-tenant reads/writes are blocked even without WHERE filters.
- `users` is a global identity table (one user can belong to multiple
  organizations via `memberships`); access to user rows must be mediated
  through organization memberships at the service layer (Phase 2B).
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


def build_enable_rls_statements() -> list[str]:
    """Return PostgreSQL DDL enabling and forcing RLS on all tenant tables.

    All policies fail closed: when `app.current_organization_id` is unset or
    empty, `NULLIF(..., '')` evaluates to NULL and matches zero rows.
    """
    statements: list[str] = []

    org_expr = f"NULLIF(current_setting('{TENANT_CONTEXT_SETTING}', true), '')::uuid"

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
