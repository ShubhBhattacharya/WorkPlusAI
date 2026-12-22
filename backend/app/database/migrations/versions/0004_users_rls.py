"""Enable and force non-recursive membership-scoped RLS on users table.

Revision ID: 0004_users_rls
Revises: 0003_runtime_privileges
Create Date: 2026-12-22

Closes: F-01 (Critical).
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

from app.database.rls import (
    build_disable_users_rls_statements,
    build_enable_users_rls_statements,
)

revision: str = "0004_users_rls"
down_revision: str | Sequence[str] | None = "0003_runtime_privileges"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return
    for stmt in build_enable_users_rls_statements():
        op.execute(stmt)


def downgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return
    for stmt in build_disable_users_rls_statements():
        op.execute(stmt)
