"""Alembic offline PostgreSQL SQL generation check (does not require live PostgreSQL)."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from pytest import CaptureFixture

BACKEND_DIR = Path(__file__).resolve().parent.parent

REQUIRED_TABLES = (
    "organizations",
    "users",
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


def test_alembic_offline_postgresql_upgrade_sql(capsys: CaptureFixture[str]) -> None:
    alembic_cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(BACKEND_DIR / "app" / "database" / "migrations"))
    command.upgrade(alembic_cfg, "head", sql=True)

    output = capsys.readouterr().out
    for table in REQUIRED_TABLES:
        assert f"CREATE TABLE {table}" in output, f"Missing CREATE TABLE for {table}"

    assert "ENABLE ROW LEVEL SECURITY" in output
    assert "FORCE ROW LEVEL SECURITY" in output
    assert "CREATE POLICY projects_tenant_isolation ON projects" in output
    assert "JSONB" in output
    assert "UUID" in output
