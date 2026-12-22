# WorkPlus AI — Security Rules & Tenant Isolation Status

**Phase:** 2A — Backend & Database Foundation (Hardened & Live-PG RLS Verified)  
**Notice:** Tenant security is **NOT production-ready** until Phase 2B authentication, verified `TenantContext` derivation from signed sessions/tokens, and RBAC middleware are implemented and verified.

## 1. Core Security Principles

1. **Frontend is never a security boundary.** All access control and tenant scoping must be enforced by the backend and database.
2. **Fail-closed tenant context.** PostgreSQL RLS policies use `NULLIF(current_setting('app.current_organization_id', true), '')::uuid`, returning zero rows whenever the session setting is absent or empty.
3. **No unrestricted tenant queries.** Every repository for tenant-owned tables inherits `TenantScopedRepository`, which requires an explicit `TenantContext`.
4. **No secrets in code or Git.** `DATABASE_URL`, passwords, tokens, and API keys are loaded from environment variables only. `.env.example` contains placeholders only.
5. **No raw secrets in database tables.** `integrations` stores non-secret `config` and an external `secret_ref`; `IntegrationRead` intentionally excludes `secret_ref`.
6. **Human approval remains mandatory.** AI recommendations (`recommendations`) are strictly separated from assigned tasks (`tasks`) and tracked via `approvals`.
7. **Auditability.** Security-relevant operations and decisions map to `audit_logs` with `ON DELETE SET NULL` on `actor_user_id` so history survives user deletion.

## 2. Implemented Protections (Phase 2A)

- Environment validation in `app/core/config.py`:
  - Rejects unsupported `DATABASE_URL` schemes.
  - Treats placeholder values (`REPLACE_WITH_`, `CHANGE_ME`) as unconfigured.
  - `/api/v1/health/ready` never exposes connection strings, usernames, passwords, or hostnames.
- Explicit `TenantContext` dataclass (`organization_id` validated as `UUID`).
- `TenantScopedRepository`:
  - Calls `apply_tenant_context()` (transaction-local `set_config(..., true)` on PostgreSQL).
  - Scopes every `get_by_id`, `require_by_id`, and `list_all` query by `organization_id`.
  - Pins writes to `context.organization_id` and rejects mismatched `organization_id` values (`TenantAccessError`).
  - Rejects cross-organization deletes (`TenantAccessError`).
- Service-layer cross-entity ownership checks in `WorkService` and `ReportingService` (rejects attaching a task, project, department, or report to records outside the active organization).
- PostgreSQL RLS policy DDL (`backend/app/database/rls.py`) applied inside `0001_initial_schema.py` for PostgreSQL dialect (`ENABLE` + `FORCE ROW LEVEL SECURITY`).
- Local `docker-compose.yml` binds PostgreSQL port to `127.0.0.1` only and requires `POSTGRES_USER` and `POSTGRES_PASSWORD` from local `.env`.

## 3. Planned Protections (NOT Yet Implemented — Phase 2B+)

| Protection | Target Phase | Notes |
|---|---|---|
| Secure user authentication (password hashing with Argon2id/bcrypt, sessions/JWT, logout, password reset) | Phase 2B | `users.password_hash` exists as nullable placeholder only |
| Verified `TenantContext` derivation from authenticated membership | Phase 2B | Services currently accept caller-provided `TenantContext` for foundation testing |
| RBAC permission enforcement middleware (`Owner`, `Admin`, `Manager`, `Team Leader`, `Employee`) | Phase 2B | Roles defined in `UserRole` enum matching `USER_ROLES.md` |
| Dedicated non-superuser, non-`BYPASSRLS` PostgreSQL runtime role | Phase 2A (local) / Phase 2B (env) | `workplus_app` verified locally (`NOSUPERUSER`, `NOBYPASSRLS`, non-owner, no `alembic_version` access); separate `MIGRATION_DATABASE_URL` supported |
| Live PostgreSQL RLS integration tests (no `WHERE` clause leak tests) | **Verified — Phase 2A** | `7/7` passed in `backend/tests/test_postgres_rls.py` against `postgres:16-alpine` via Docker |
| Rate limiting, security headers, CSRF/cookie policy, audit middleware | Phase 2B / Phase 8 | Required before pilot exposure |
| External secret manager integration & encrypted integration credentials | Later phase | Only `secret_ref` placeholder column exists today |
