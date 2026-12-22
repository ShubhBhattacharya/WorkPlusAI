"""Convert tenant-to-tenant and tenant-to-user FKs to composite tenant-scoped FKs.

Revision ID: 0005_composite_tenant_fks
Revises: 0004_users_rls
Create Date: 2026-12-22

Closes: F-03 (High), F-04 (High).
Note: Requires PostgreSQL 15+ for column-specific `ON DELETE SET NULL (column)`.
      Batch B optimistic locking (`versions`) will follow this revision.
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0005_composite_tenant_fks"
down_revision: str | Sequence[str] | None = "0004_users_rls"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Parent tenant tables requiring UNIQUE (organization_id, id).
# `memberships` already has UNIQUE (organization_id, user_id) (`uq_memberships_org_user`).
_PARENT_UNIQUE_KEYS: tuple[tuple[str, str], ...] = (
    ("departments", "uq_departments_org_id"),
    ("projects", "uq_projects_org_id"),
    ("ai_analyses", "uq_ai_analyses_org_id"),
    ("recommendations", "uq_recommendations_org_id"),
    ("tasks", "uq_tasks_org_id"),
    ("website_scans", "uq_website_scans_org_id"),
)

# (table, old_fk_name, new_fk_name, child_col, ref_table, ref_col, ondelete_action)
_COMPOSITE_FKS: tuple[tuple[str, str, str, str, str, str, str], ...] = (
    # 13 tenant-to-tenant foreign keys
    ("memberships", "fk_memberships_department_id_departments", "fk_memberships_org_department", "department_id", "departments", "id", "SET NULL (department_id)"),
    ("projects", "fk_projects_department_id_departments", "fk_projects_org_department", "department_id", "departments", "id", "SET NULL (department_id)"),
    ("daily_reports", "fk_daily_reports_project_id_projects", "fk_daily_reports_org_project", "project_id", "projects", "id", "SET NULL (project_id)"),
    ("ai_analyses", "fk_ai_analyses_department_id_departments", "fk_ai_analyses_org_department", "department_id", "departments", "id", "SET NULL (department_id)"),
    ("ai_analyses", "fk_ai_analyses_project_id_projects", "fk_ai_analyses_org_project", "project_id", "projects", "id", "SET NULL (project_id)"),
    ("recommendations", "fk_recommendations_analysis_id_ai_analyses", "fk_recommendations_org_analysis", "analysis_id", "ai_analyses", "id", "CASCADE"),
    ("recommendations", "fk_recommendations_project_id_projects", "fk_recommendations_org_project", "project_id", "projects", "id", "SET NULL (project_id)"),
    ("tasks", "fk_tasks_project_id_projects", "fk_tasks_org_project", "project_id", "projects", "id", "SET NULL (project_id)"),
    ("tasks", "fk_tasks_source_recommendation_id_recommendations", "fk_tasks_org_source_recommendation", "source_recommendation_id", "recommendations", "id", "SET NULL (source_recommendation_id)"),
    ("task_updates", "fk_task_updates_task_id_tasks", "fk_task_updates_org_task", "task_id", "tasks", "id", "CASCADE"),
    ("approvals", "fk_approvals_recommendation_id_recommendations", "fk_approvals_org_recommendation", "recommendation_id", "recommendations", "id", "CASCADE"),
    ("website_scans", "fk_website_scans_project_id_projects", "fk_website_scans_org_project", "project_id", "projects", "id", "SET NULL (project_id)"),
    ("scan_findings", "fk_scan_findings_scan_id_website_scans", "fk_scan_findings_org_scan", "scan_id", "website_scans", "id", "CASCADE"),
    # 13 tenant-to-user foreign keys -> memberships(organization_id, user_id)
    ("departments", "fk_departments_lead_user_id_users", "fk_departments_org_lead_member", "lead_user_id", "memberships", "user_id", "SET NULL (lead_user_id)"),
    ("projects", "fk_projects_manager_user_id_users", "fk_projects_org_manager_member", "manager_user_id", "memberships", "user_id", "SET NULL (manager_user_id)"),
    ("daily_reports", "fk_daily_reports_user_id_users", "fk_daily_reports_org_user_member", "user_id", "memberships", "user_id", "CASCADE"),
    ("ai_analyses", "fk_ai_analyses_subject_user_id_users", "fk_ai_analyses_org_subject_member", "subject_user_id", "memberships", "user_id", "SET NULL (subject_user_id)"),
    ("ai_analyses", "fk_ai_analyses_requested_by_user_id_users", "fk_ai_analyses_org_requester_member", "requested_by_user_id", "memberships", "user_id", "SET NULL (requested_by_user_id)"),
    ("recommendations", "fk_recommendations_suggested_assignee_user_id_users", "fk_recommendations_org_assignee_member", "suggested_assignee_user_id", "memberships", "user_id", "SET NULL (suggested_assignee_user_id)"),
    ("tasks", "fk_tasks_assignee_user_id_users", "fk_tasks_org_assignee_member", "assignee_user_id", "memberships", "user_id", "SET NULL (assignee_user_id)"),
    ("tasks", "fk_tasks_created_by_user_id_users", "fk_tasks_org_creator_member", "created_by_user_id", "memberships", "user_id", "SET NULL (created_by_user_id)"),
    ("task_updates", "fk_task_updates_author_user_id_users", "fk_task_updates_org_author_member", "author_user_id", "memberships", "user_id", "SET NULL (author_user_id)"),
    ("approvals", "fk_approvals_reviewer_user_id_users", "fk_approvals_org_reviewer_member", "reviewer_user_id", "memberships", "user_id", "SET NULL (reviewer_user_id)"),
    ("notifications", "fk_notifications_recipient_user_id_users", "fk_notifications_org_recipient_member", "recipient_user_id", "memberships", "user_id", "CASCADE"),
    ("audit_logs", "fk_audit_logs_actor_user_id_users", "fk_audit_logs_org_actor_member", "actor_user_id", "memberships", "user_id", "SET NULL (actor_user_id)"),
    ("website_scans", "fk_website_scans_requested_by_user_id_users", "fk_website_scans_org_requester_member", "requested_by_user_id", "memberships", "user_id", "SET NULL (requested_by_user_id)"),
)


def upgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return

    for table, uq_name in _PARENT_UNIQUE_KEYS:
        op.execute(f"ALTER TABLE {table} ADD CONSTRAINT {uq_name} UNIQUE (organization_id, id);")

    for table, old_fk, new_fk, child_col, ref_table, ref_col, ondelete in _COMPOSITE_FKS:
        op.execute(f"ALTER TABLE {table} DROP CONSTRAINT {old_fk};")
        op.execute(
            f"ALTER TABLE {table} ADD CONSTRAINT {new_fk} "
            f"FOREIGN KEY (organization_id, {child_col}) "
            f"REFERENCES {ref_table} (organization_id, {ref_col}) "
            f"ON DELETE {ondelete};"
        )


def downgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return

    for table, old_fk, new_fk, child_col, ref_table, _ref_col, ondelete in reversed(_COMPOSITE_FKS):
        op.execute(f"ALTER TABLE {table} DROP CONSTRAINT {new_fk};")
        orig_ref_table = "users" if ref_table == "memberships" and child_col != "department_id" else ref_table
        orig_ondelete = "CASCADE" if ondelete == "CASCADE" else "SET NULL"
        op.execute(
            f"ALTER TABLE {table} ADD CONSTRAINT {old_fk} "
            f"FOREIGN KEY ({child_col}) "
            f"REFERENCES {orig_ref_table} (id) "
            f"ON DELETE {orig_ondelete};"
        )

    for table, uq_name in reversed(_PARENT_UNIQUE_KEYS):
        op.execute(f"ALTER TABLE {table} DROP CONSTRAINT {uq_name};")
