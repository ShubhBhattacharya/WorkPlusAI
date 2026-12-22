"""Idempotently provision the dedicated non-superuser PostgreSQL runtime role.

Reads owner connection (`MIGRATION_DATABASE_URL`) and runtime credentials
(`RUNTIME_DB_USER`, `RUNTIME_DB_PASSWORD`) from the environment or local `.env`.
Never logs or prints passwords.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from psycopg import connect, sql

from app.database.roles import build_runtime_role_grants_sql, validate_role_name


def _psycopg_dsn(sqlalchemy_url: str) -> str:
    return sqlalchemy_url.replace("postgresql+psycopg://", "postgresql://", 1)


def main() -> None:
    root_env = Path(__file__).resolve().parent.parent.parent / ".env"
    if root_env.exists():
        load_dotenv(root_env)

    owner_url = os.environ.get("MIGRATION_DATABASE_URL")
    runtime_user = validate_role_name(os.environ.get("RUNTIME_DB_USER", "workplus_app"))
    runtime_password = os.environ.get("RUNTIME_DB_PASSWORD")

    if not owner_url:
        raise SystemExit("MIGRATION_DATABASE_URL is required in environment or .env.")
    if not runtime_password or "REPLACE_WITH_" in runtime_password:
        raise SystemExit("RUNTIME_DB_PASSWORD must be set to a real local value in .env.")

    with connect(_psycopg_dsn(owner_url), autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (runtime_user,))
            exists = cur.fetchone() is not None

            if not exists:
                cur.execute(
                    sql.SQL(
                        "CREATE ROLE {role} LOGIN PASSWORD {pwd} "
                        "NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS"
                    ).format(
                        role=sql.Identifier(runtime_user),
                        pwd=sql.Literal(runtime_password),
                    )
                )
            else:
                cur.execute(
                    sql.SQL(
                        "ALTER ROLE {role} LOGIN PASSWORD {pwd} "
                        "NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS"
                    ).format(
                        role=sql.Identifier(runtime_user),
                        pwd=sql.Literal(runtime_password),
                    )
                )

            for stmt in build_runtime_role_grants_sql(runtime_user):
                cur.execute(stmt)

    print(f"Runtime role '{runtime_user}' configured (NOSUPERUSER, NOBYPASSRLS, least-privilege DML).")


if __name__ == "__main__":
    main()
