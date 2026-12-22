# WorkPlus AI — Batch A Security Remediation Report (R1–R3)

**Date:** 2026-12-22  
**Repository:** `ShubhBhattacharya/WorkPlusAI`  
**Branch:** `feature/phase2-backend-foundation`  
**Starting Commit SHA:** `ccc5445cb510982e492139b2b26e2f6cdf05b604`  
**Final Commit SHA:** Reported in Git push output / reply *(a commit cannot embed its own SHA)*  
**PostgreSQL Version:** `PostgreSQL 16.16 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit`  
**Runtime Role:** `workplus_app` (`NOSUPERUSER`, `NOBYPASSRLS`, `NOCREATEDB`, `NOCREATEROLE`, `NOINHERIT`, owns `0` tables)  
**Status:** **Batch A (R1–R3) Complete & Verified** — Stopped before Batch B (`R4–R22`) and Gate 1 (Phase 2B).

---

## 1. Migrations Created

Existing committed migrations (`0001_initial_schema.py`, `0002_task_updates_status_checks.py`) were **not modified**.

| Revision | File | Purpose | Findings Closed |
|---|---|---|---|
| `0003_runtime_privileges` | `backend/app/database/migrations/versions/0003_runtime_privileges.py` | Revokes `CREATE`/`USAGE` on schema `public` from `PUBLIC`; clears default privileges for future objects; replaces broad grants with explicit table/column allow-list; locks down `organizations` (`SELECT` only), `audit_logs` & `approvals` (`SELECT, INSERT` only), `users` (column-level `SELECT`/`UPDATE`, excluding `password_hash`); installs unconditional `BEFORE UPDATE OR DELETE` trigger `trg_audit_logs_immutable` (`ERRCODE = '42501'`, pinned `search_path = public, pg_temp`). | **F-02, F-05, F-06, F-23**, privilege half of **F-01** |
| `0004_users_rls` | `backend/app/database/migrations/versions/0004_users_rls.py` | Enables & forces RLS on `users` with non-recursive membership-scoped `FOR SELECT` and `FOR UPDATE` policies (`EXISTS` over `memberships` matching `app.current_organization_id`). No `INSERT`/`DELETE` policies for runtime role. | **F-01 (Critical)** |
| `0005_composite_tenant_fks` | `backend/app/database/migrations/versions/0005_composite_tenant_fks.py` | Adds `UNIQUE (organization_id, id)` on 6 parent tenant tables (`departments`, `projects`, `ai_analyses`, `recommendations`, `tasks`, `website_scans`); converts all **13 tenant-to-tenant FKs** and all **13 tenant-to-user FKs** (`→ memberships(organization_id, user_id)`) to composite tenant-scoped FKs using PostgreSQL 16 column-specific `ON DELETE SET NULL (<col>)` on nullable columns. | **F-03, F-04** |

> *Sequencing note:* `PHASE2B_IMPLEMENTATION_TASKS.md` originally numbered R7 optimistic locking as `0005_versions`. Because R3 required a schema migration in Batch A, R3 uses `0005_composite_tenant_fks`; R7 will follow as `0006_versions` in Batch B.

---

## 2. Files Changed (Batch A)

- **Modified:**
  - `docs/adr/ADR-001-gate0-tenant-security.md` — Finalized against the 3 Claude audit docs, including explicit **F-07** trust-boundary statement.
  - `backend/app/database/roles.py` — Explicit per-table & per-column allow-list, schema/default-privilege hardening.
  - `backend/app/database/rls.py` — Added `build_enable_users_rls_statements()` / `build_disable_users_rls_statements()` and F-07 docstring warning.
  - `backend/scripts/setup_runtime_role.py` — Reuses exact shared allow-list with `owner_role` default-privilege revocation.
  - `backend/app/models/work.py`, `intelligence.py`, `platform.py` — Added `UniqueConstraint("organization_id", "id", name="org_id")` on 6 parent tenant tables.
  - `backend/app/repositories/organization.py` — Documented `UserRepository.create` as owner/bootstrap-only.
  - `backend/tests/test_postgres_rls.py` — Updated owner-only teardown to handle unconditional `trg_audit_logs_immutable`.
- **Created:**
  - `backend/app/database/migrations/versions/0003_runtime_privileges.py`
  - `backend/app/database/migrations/versions/0004_users_rls.py`
  - `backend/app/database/migrations/versions/0005_composite_tenant_fks.py`
  - `backend/tests/test_batch_a_security.py`
  - `BATCH_A_SECURITY_REMEDIATION_REPORT.md`
- **Untouched:** `frontend/`, `0001_initial_schema.py`, `0002_task_updates_status_checks.py`, `main`, `feature/phase1-foundation`, production.

---

## 3. Acceptance Criteria Status (R1–R3)

| Task | Criterion / Test | Status | Evidence |
|---|---|---|---|
| **R1** | Explicit allow-list replaces `ALL TABLES` grant; `PUBLIC` schema `CREATE`/`USAGE` revoked; default privileges cleared | **PASS** | `test_r1_runtime_privilege_allow_list_exact` + live `\dn+ public` |
| **R1** | `REG-F02-1` / `RLS-016` — `audit_logs` append-only (`UPDATE`/`DELETE`/`TRUNCATE` blocked with `42501`, trigger blocks owner too) | **PASS** | `test_r1_reg_f02_audit_logs_append_only_and_trigger` |
| **R1** | `approvals` append-only (`UPDATE`/`DELETE`/`TRUNCATE` blocked with `42501`) | **PASS** | `test_r1_approvals_append_only_for_runtime` |
| **R1** | `REG-F05-1` / `RLS-017` — `organizations` read-only (`INSERT`/`UPDATE`/`DELETE` blocked with `42501`) | **PASS** | `test_r1_reg_f05_organizations_readonly_for_runtime` |
| **R1** | `REG-F06-1` / `RLS-018` — `users.password_hash` unreadable with & without tenant context (`42501`) | **PASS** | `test_r1_reg_f06_password_hash_unreadable_with_and_without_context` |
| **R2** | `REG-F01-1/2/3` / `RLS-010` — `users` `ENABLE` + `FORCE RLS`, non-recursive membership policy, multi-org isolation, cross-tenant `UPDATE`/`DELETE` blocked (`42501` / `0` rows) | **PASS** | `test_r2_reg_f01_users_rls_and_multi_org_isolation` |
| **R3** | Complete 26-relationship cross-tenant pre-check before migration | **PASS** | `0 rows` across all 13 tenant-to-tenant + 13 tenant-to-user checks |
| **R3** | `REG-F03-1/2/3` — Composite FKs reject cross-tenant project, user, dept, task, recommendation, scan refs (`23503`) | **PASS** | `test_r3_reg_f03_composite_fks_reject_cross_tenant_references` |
| **R3** | `REG-F04-1` — Foreign-tenant UUID and random UUID fail with identical error class & SQLSTATE (`23503`) | **PASS** | `test_r3_reg_f04_foreign_and_random_ids_fail_identically` |
| **R3** | PG 16 column-specific `ON DELETE SET NULL (department_id)` preserves `organization_id` | **PASS** | `test_r3_column_specific_on_delete_set_null_preserves_org_id` |

---

## 4. Before / After Privilege Comparison (`workplus_app`)

| Object | Before Batch A | After Batch A (Verified in PG `16.16`) |
|---|---|---|
| Schema `public` (`PUBLIC`) | `USAGE` granted to `PUBLIC` | **`CREATE` and `USAGE` revoked from `PUBLIC`** |
| Schema `public` (`workplus_app`) | `USAGE` | `USAGE` only (`CREATE = false`) |
| `alembic_version` | Denied | Denied (`SELECT/INSERT/UPDATE/DELETE/TRUNCATE = false`) |
| `organizations` | `SELECT, INSERT, UPDATE, DELETE` | **`SELECT` only** |
| `audit_logs` | `SELECT, INSERT, UPDATE, DELETE` | **`SELECT, INSERT` only** + `trg_audit_logs_immutable` (`O`) |
| `approvals` | `SELECT, INSERT, UPDATE, DELETE` | **`SELECT, INSERT` only** |
| `users` (table-level) | `SELECT, INSERT, UPDATE, DELETE` | **None** (`table-level = false`) |
| `users` (column-level) | All columns incl. `password_hash` | `SELECT`: `id, email, full_name, is_active, created_at, updated_at, profile_metadata`; `UPDATE`: `full_name, profile_metadata, updated_at`; **`password_hash`, `email` UPDATE, `INSERT`, `DELETE` = DENIED** |
| `12` CRUD tenant tables | `SELECT, INSERT, UPDATE, DELETE` | `SELECT, INSERT, UPDATE, DELETE` (no `TRUNCATE`; all under `FORCE RLS`) |
| RLS-enabled app tables | `15 / 16` (`users` unprotected) | **`16 / 16` (100% of app tables protected)** |
| Composite tenant FKs | `0` | **`26`** (`13` tenant-to-tenant + `13` tenant-to-user) |

*(Note: `pg_default_acl` contains `0` broad grants — future tables created by `workplus_owner` receive zero privileges for `PUBLIC` or `workplus_app` until explicitly granted.)*

---

## 5. Verification & Test Totals

| Suite | Environment | Passed | Failed | Skipped |
|---|---|---:|---:|---:|
| Live PostgreSQL 16 security & RLS (`pytest -m postgres`) | `postgres:16-alpine` via Docker `python:3.12-slim` as `workplus_app` | **16** | **0** | **0** |
| Non-PostgreSQL unit / ORM / CRUD / tenant-guard / API / offline Alembic (`pytest -m "not postgres"`) | Host Python `3.12.10` + SQLite in-memory | **28** | **0** | **0** |
| **Combined backend total** | — | **44** | **0** | **0** |
| Frontend `npm run build` (`tsc -b && vite build`) | Host | **PASS** | — | — |
| Frontend `npm run lint` (`eslint .`) | Host | **PASS** | — | — |

### Exact Live PostgreSQL Tests Executed (`16/16` PASSED, `2.07s`)
1. `test_batch_a_security.py::test_r1_runtime_privilege_allow_list_exact`
2. `test_batch_a_security.py::test_r1_reg_f02_audit_logs_append_only_and_trigger`
3. `test_batch_a_security.py::test_r1_reg_f05_organizations_readonly_for_runtime`
4. `test_batch_a_security.py::test_r1_reg_f06_password_hash_unreadable_with_and_without_context`
5. `test_batch_a_security.py::test_r2_reg_f01_users_rls_and_multi_org_isolation`
6. `test_batch_a_security.py::test_r3_reg_f03_composite_fks_reject_cross_tenant_references`
7. `test_batch_a_security.py::test_r3_reg_f04_foreign_and_random_ids_fail_identically`
8. `test_batch_a_security.py::test_r3_column_specific_on_delete_set_null_preserves_org_id`
9. `test_batch_a_security.py::test_r1_approvals_append_only_for_runtime`
10. `test_postgres_rls.py::test_runtime_role_is_non_privileged_and_not_table_owner`
11. `test_postgres_rls.py::test_all_tenant_tables_have_rls_enabled_and_forced`
12. `test_postgres_rls.py::test_rls_isolates_all_tenant_tables_without_where_clauses`
13. `test_postgres_rls.py::test_rls_fails_closed_for_missing_empty_and_invalid_context`
14. `test_postgres_rls.py::test_rls_blocks_cross_tenant_insert_update_delete`
15. `test_postgres_rls.py::test_transaction_rollback_and_pool_reuse_do_not_leak_tenant_context`
16. `test_postgres_rls.py::test_task_updates_status_check_constraints_enforced_by_postgres`

### Migration Rollback Verification (Disposable DB `workplus_disposable_test`)
- `upgrade head` (`0001` → `0005`): **PASS**
- `downgrade 0002_task_updates_status_checks`: **PASS**
- `upgrade head` (`0002` → `0005`): **PASS**
- `downgrade base` (`0005` → base): **PASS**
- `upgrade head` (`base` → `0005`): **PASS**
- Disposable DB dropped cleanly after verification.
- `workplus_dev` upgraded non-destructively from `0002` → `0005_composite_tenant_fks (head)`.

### Minor Issue Caught & Fixed During Execution
- `test_migrations.py::test_alembic_offline_postgresql_upgrade_sql` initially failed with `AttributeError: 'MockConnection' object has no attribute 'in_transaction'` in `0003_runtime_privileges.py`. Fixed by checking `op.get_context().as_sql` before querying `pg_roles`; re-verified cleanly (`28/28` passed).

---

## 6. Remaining Unresolved Findings & Risks

- **F-07 (High — OPEN by design until Phase 2B):** Transaction-local GUCs (`app.current_organization_id`) are **NOT** proof of authenticated identity. Any runtime DB session can still call `set_config` directly. Closes only when Phase 2B implements verified sessions, active membership checks, and `0008_membership_rls_predicate`.
- **F-08 (High, latent):** Keep website scanning routes unexposed until SSRF protections exist.
- **Batch B (`R4–R9`) & Batch C (`R10–R20`):** Not started per instruction (session rebind guard, active membership enforcement, `AuditService`, optimistic locking, report actor binding, approval gate constraints, pagination, allow-lists, CORS/config/probe/dependency hygiene).
- **CI gate (`R21`):** GitHub Actions PostgreSQL 16 workflow not created yet.
- **Host Windows note:** Windows Application Control blocks host `psycopg_binary` inside `backend\.venv`; live PG16 tests run inside Docker `python:3.12-slim` on `workplus_default`.
- **Pre-existing warning:** Starlette `TestClient`/`httpx` deprecation warning in `pytest` (`1` warning, non-blocking).

---

## 7. Explicit Safety Confirmation

- **Production:** Untouched (no production DB, deployment, or credentials accessed).
- **`main` & `feature/phase1-foundation`:** Untouched.
- **`.env` / secrets:** Never printed, staged, or committed.
- **Phase 2B auth:** Not started (no login, password hashing, session tables, or endpoints added).
- **Execution stopped cleanly after Batch A (`R1–R3`).**
