"""Add CHECK constraints for task_updates status columns.

Revision ID: 0002_task_updates_status_checks
Revises: 0001_initial_schema
Create Date: 2026-12-22
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0002_task_updates_status_checks"
down_revision: str | Sequence[str] | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_VALID_STATUSES = "('todo', 'in_progress', 'blocked', 'in_review', 'completed', 'cancelled')"


def upgrade() -> None:
    op.create_check_constraint(
        "previous_status",
        "task_updates",
        f"previous_status IS NULL OR previous_status IN {_VALID_STATUSES}",
    )
    op.create_check_constraint(
        "new_status",
        "task_updates",
        f"new_status IS NULL OR new_status IN {_VALID_STATUSES}",
    )


def downgrade() -> None:
    op.drop_constraint("new_status", "task_updates", type_="check")
    op.drop_constraint("previous_status", "task_updates", type_="check")
