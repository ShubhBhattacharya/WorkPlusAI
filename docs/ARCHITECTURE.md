# WorkPlus AI — Backend Architecture

**Phase:** 2A — Backend & Database Foundation  
**Style:** Modular Monolith (FastAPI + SQLAlchemy 2 + PostgreSQL)

## 1. Overview

WorkPlus AI uses a **modular monolith** architecture so early development stays simple, portable, strongly typed, and easy to test while preserving clean boundaries for future extraction if scale ever requires it.

Business rules, tenant isolation, calculations, and approval decisions remain in deterministic Python application code—never in prompts or frontend-only checks.

## 2. Layered Backend Structure (`backend/app/`)

```text
backend/
  alembic.ini                 # Alembic config (no credentials stored)
  pytest.ini                  # Pytest configuration
  app/
    main.py                   # FastAPI app factory, CORS, / and /health, /api/v1 mount
    core/                     # Settings (Pydantic Settings), StrEnums, exceptions, TenantContext
    database/                 # Declarative Base, mixins, lazy engine/session, RLS SQL, Alembic migrations
    models/                   # SQLAlchemy 2 ORM models (16 tables)
    schemas/                  # Pydantic v2 validation & response schemas
    repositories/             # TenantScopedRepository & root/domain repositories
    services/                 # Business logic & cross-entity tenant guards
    api/v1/endpoints/         # Thin HTTP route handlers delegating to services
    modules/                  # Placeholder for future domain module facades (auth in Phase 2B)
    integrations/             # Placeholder for provider-independent AI Gateway & third-party adapters
    workers/                  # Placeholder for scheduled/background jobs (automatic daily analysis)
  tests/                      # Pytest suite (config, models, schemas, CRUD, tenant isolation, API, migrations)
```

### Dependency Direction
1. `api/v1/endpoints/` → calls `services/`, validates via `schemas/`.
2. `services/` → enforces `TenantContext`, cross-entity ownership, and business rules; calls `repositories/`.
3. `repositories/` → requires `TenantContext` for tenant-owned tables, calls `apply_tenant_context()` on PostgreSQL, executes SQLAlchemy 2 queries against `models/`.
4. `models/` → defines schema structure using `database/base.py` mixins and `core/enums.py`.
5. `core/` and `database/` → zero dependency on HTTP transport (`FastAPI`).

## 3. Multi-Tenant Design

- Every tenant-owned table inherits `TenantOwnedMixin` with a non-null, indexed `organization_id` foreign key pointing to `organizations.id`.
- `TenantScopedRepository` rejects construction without an explicit `TenantContext` and automatically filters reads/lists by `organization_id`, pins writes to `context.organization_id`, and rejects mismatched `organization_id` arguments or cross-tenant deletes.
- Services (`WorkService`, `ReportingService`) verify referenced foreign entities (departments, projects, tasks, member users) belong to the active organization before creating or updating records.
- On PostgreSQL, `apply_tenant_context()` binds `app.current_organization_id` using transaction-local `set_config(..., is_local=true)` so pooled connections cannot leak tenant context across requests.
- `backend/app/database/rls.py` defines fail-closed `ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY` policies applied in migration `0001_initial_schema` when running against PostgreSQL.

## 4. Implemented vs. Planned

| Capability | Status in Phase 2A |
|---|---|
| FastAPI app factory, CORS, `/`, `/health`, `/api/v1/health`, `/api/v1/health/ready` | **Implemented** |
| Environment-based Pydantic Settings (`DATABASE_URL` lazy loading) | **Implemented** |
| SQLAlchemy 2 ORM models for all 16 core tables | **Implemented** |
| Pydantic v2 validation/read schemas | **Implemented** |
| Tenant-scoped repositories & cross-entity service guards | **Implemented** |
| Alembic setup, `0001_initial_schema` migration & PostgreSQL RLS DDL | **Implemented (offline SQL verified)** |
| Local `docker-compose.yml` for PostgreSQL 16 | **Implemented (daemon not started in this environment)** |
| Authentication, password hashing, JWT/sessions, RBAC middleware | **Planned — Phase 2B** |
| Non-superuser PostgreSQL runtime role & live RLS verification | **Planned — Phase 2B (requires running PostgreSQL)** |
| Domain CRUD HTTP API endpoints | **Planned — Phase 2B / Phase 3** |
| Provider-independent AI Gateway & background workers | **Planned — Phase 5+** |
