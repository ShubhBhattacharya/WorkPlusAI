"""PostgreSQL runtime role provisioning SQL helpers.

Security model:
- Migrations and schema DDL execute as the table-owner role (`MIGRATION_DATABASE_URL`).
- Application runtime connects as a dedicated NON-SUPERUSER, non-BYPASSRLS,
  non-table-owner role (`workplus_app`) so PostgreSQL RLS policies are strictly
  enforced even if an application query omits a WHERE clause.
"""

from __future__ import annotations

import re

_ROLE_NAME_RE = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


def validate_role_name(role_name: str) -> str:
    if not _ROLE_NAME_RE.match(role_name):
        raise ValueError(f"Invalid PostgreSQL role name: {role_name!r}")
    return role_name


def build_runtime_role_grants_sql(role_name: str = "workplus_app") -> list[str]:
    """Return least-privilege DML grants for an existing non-owner runtime role."""
    role = validate_role_name(role_name)
    return [
        f"REVOKE ALL ON SCHEMA public FROM {role};",
        f"GRANT USAGE ON SCHEMA public TO {role};",
        f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {role};",
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {role};",
        f"REVOKE ALL ON TABLE alembic_version FROM {role};",
    ]
