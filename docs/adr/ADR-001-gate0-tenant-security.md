# ADR-001: Gate 0 Tenant Security & Database Hardening Decisions

- **Status:** Accepted for Batch A (R1–R3) — Reconciled against `PHASE2A_CODE_AUDIT.md`, `PHASE2B_SECURITY_TEST_PLAN.md`, and `PHASE2B_IMPLEMENTATION_TASKS.md`
- **Date:** 2026-12-22
- **Branch / Starting Commit:** `feature/phase2-backend-foundation` @ `ccc5445cb510982e492139b2b26e2f6cdf05b604`
- **Target Database:** Local PostgreSQL `16.16` (`workplus-postgres-dev`, `postgres:16-alpine`)
- **Scope:** Records Gate 0 architecture decisions for F-01, F-02, F-03, F-04, F-05, F-06, F-07, F-09, approval workflow integrity, 5-role authorization, and audit immutability.

---

## Decision Summary

| Finding / Area | Decision | Implemented In |
|---|---|---|
| **F-01** (`users` table RLS) | Enable + `FORCE ROW LEVEL SECURITY` on `users` with non-recursive membership-scoped `SELECT` and `UPDATE` policies (`EXISTS` over `memberships` matching `app.current_organization_id`). No `INSERT`/`DELETE` policy for runtime role. | Migration `0004_users_rls` (Batch A — R2) |
| **F-02** (`audit_logs` immutability) | Grant `workplus_app` only `SELECT, INSERT` on `audit_logs` (revoke `UPDATE, DELETE, TRUNCATE`) plus an unconditional `BEFORE UPDATE OR DELETE` trigger raising SQLSTATE `42501`. | Migration `0003_runtime_privileges` (Batch A — R1) |
| **F-03 / F-04** (composite tenant FKs & UUID oracle) | Add `UNIQUE (organization_id, id)` on 6 parent tenant tables. Convert all 13 tenant-to-tenant FKs to composite `(organization_id, <fk>)` and all 13 tenant-to-user FKs to composite `(organization_id, <user_fk>) → memberships(organization_id, user_id)`, using PG 16 column-specific `ON DELETE SET NULL (<col>)` on nullable columns. | Migration `0005_composite_tenant_fks` (Batch A — R3) |
| **F-05** (`organizations` deletion) | Grant `workplus_app` only `SELECT` on `organizations` (revoke `INSERT, UPDATE, DELETE, TRUNCATE`). | Migration `0003_runtime_privileges` (Batch A — R1) |
| **F-06** (`users.password_hash` exposure) | Revoke table-level `SELECT`/`UPDATE` on `users` from `workplus_app`. Grant column-level `SELECT` on `(id, email, full_name, is_active, created_at, updated_at, profile_metadata)` and column-level `UPDATE` on `(full_name, profile_metadata, updated_at)` only. `password_hash` is completely unreadable and unwritable by `workplus_app`. | Migration `0003_runtime_privileges` (Batch A — R1) |
| **F-07** (trusted tenant identity) | **Explicitly NOT solved by RLS or GUCs alone.** Transaction-local GUCs (`app.current_organization_id`, `app.current_user_id`) are **isolation mechanisms, NOT authentication**. Actual fix lands in Phase 2B (verified session → active membership → `TenantContext` + `0008_membership_rls_predicate`). | **Open — Phase 2B (B5, B9)** |
| **F-09** (session tenant binding) | One session per tenant context; `apply_tenant_context` records `session.info["tenant_org_id"]` and refuses switching organizations mid-transaction. | Batch B (R4) |
| **Approval workflow integrity (F-14)** | Make `approvals` append-only (`SELECT, INSERT` only) in R1 now. Add `requested_by_user_id`, cross-table self-approval trigger, partial unique index, and service state machine in Batch B (R9). | Partial R1 now; full R9 in Batch B |
| **Five-role authorization foundation** | Keep exact 5 roles from `USER_ROLES.md` (`owner`, `admin`, `manager`, `team_leader`, `employee`). Policy engine (`default deny`) lands in Phase 2B (B10). | Phase 2B (B10) |
| **Audit log integrity (F-11)** | DB-level append-only enforced in R1 (`0003_runtime_privileges`). Application-level `AuditService` wiring lands in Batch B (R6). | Partial R1 now; full R6 in Batch B |
| **Schema & default privileges (F-23)** | Replace `GRANT ... ON ALL TABLES` with explicit per-table/column allow-list in `0003_runtime_privileges` and `roles.py`. Revoke `CREATE` and `USAGE` on schema `public` from `PUBLIC`. Revoke default privileges for future tables/functions created by `workplus_owner`. | Migration `0003_runtime_privileges` (Batch A — R1) |

---

## Detailed Design Notes

### F-01: `users` RLS & Recursion Analysis
- `users` policy:
  ```sql
  CREATE POLICY users_select_in_tenant ON users
    FOR SELECT
    USING (EXISTS (
      SELECT 1 FROM memberships m
      WHERE m.user_id = users.id
        AND m.organization_id = NULLIF(current_setting('app.current_organization_id', true), '')::uuid
    ));
  CREATE POLICY users_update_in_tenant ON users
    FOR UPDATE
    USING (EXISTS (
      SELECT 1 FROM memberships m
      WHERE m.user_id = users.id
        AND m.organization_id = NULLIF(current_setting('app.current_organization_id', true), '')::uuid
    ))
    WITH CHECK (EXISTS (
      SELECT 1 FROM memberships m
      WHERE m.user_id = users.id
        AND m.organization_id = NULLIF(current_setting('app.current_organization_id', true), '')::uuid
    ));
  ```
- **Why no recursion occurs:** `memberships_tenant_isolation` evaluates only `memberships.organization_id = NULLIF(current_setting('app.current_organization_id', true), '')::uuid` and never references `users`. Thus policy evaluation terminates in one hop.
- **No `SECURITY DEFINER` used in Batch A:** Pre-auth user lookup and credential verification belong to Phase 2B (`workplus_auth` role with dedicated, pinned-`search_path`, non-dynamic `SECURITY DEFINER` functions).
- **Multi-organization users:** A user belonging to both Organization A and Organization B is visible under context A (via their A membership) and under context B (via their B membership). A user belonging only to B is completely invisible and unmodifiable from context A.
- **Note on column-level `UPDATE`:** Because `users` is a shared global table, **R1+R2 still do not permit `workplus_app` to change `email`, `password_hash`, `is_active`, or `id`, nor to `INSERT`/`DELETE` `users`.** Only `full_name`, `profile_metadata`, and `updated_at` are writable when the target user holds a membership in the active tenant.

### F-03 / F-04: Composite Foreign Keys & `ON DELETE` Semantics
- **PostgreSQL 16 feature used:** Column-specific `ON DELETE SET NULL (<col>)` ensures deleting a referenced department/project/task/recommendation/membership nulls **only** the nullable reference column, leaving `organization_id` intact (`NOT NULL`).
- **Existence oracle closure (F-04):** Inserting a task/report referencing either a foreign-tenant UUID or a random nonexistent UUID fails with the **identical** PostgreSQL error class (`IntegrityError`) and SQLSTATE **`23503`** (`foreign_key_violation`).
- **Immutability interaction (`audit_logs`):** Because `audit_logs` carries an unconditional `BEFORE UPDATE OR DELETE` trigger, hard-deleting a `memberships` row for a user who has `audit_logs` entries is blocked by the database. This intentionally enforces **soft-deactivation (`memberships.status = 'suspended'`)** over hard-deleting historical actors.
- **Cross-dialect note:** SQLite does not support column-specific `ON DELETE SET NULL (col)` syntax. Composite FKs are applied authoritatively in PostgreSQL migration `0005_composite_tenant_fks` and verified directly against PostgreSQL `16.16`.

### F-07: Critical Trust-Boundary Statement
> **PostgreSQL transaction-local custom GUC values (`app.current_organization_id`, `app.current_user_id`) are NOT proof of authenticated identity.** Any database session holding `workplus_app` credentials can call `set_config('app.current_organization_id', '<any-uuid>', true)` directly. Even a membership-based RLS policy cannot stop a compromised SQL session from forging `app.current_user_id`.
>
> **Real trust boundary:**
> 1. End users NEVER connect to PostgreSQL directly; only the FastAPI backend holds `workplus_app` credentials.
> 2. Phase 2B will derive `TenantContext` solely from a verified server-side session token + active `memberships` row.
> 3. Parameterized SQLAlchemy queries prevent arbitrary SQL injection into the runtime session.
> 4. RLS provides defense-in-depth against missing `WHERE` clauses and cross-tenant application bugs.
> 5. **F-07 remains OPEN until Phase 2B (`B5`, `B9`).**

### `SECURITY DEFINER` Guardrails (Deferred to Phase 2B `B2`)
No `SECURITY DEFINER` function is introduced in Batch A. Any future Phase 2B `SECURITY DEFINER` function must:
- Be owned by a dedicated non-login role.
- Pin `SET search_path = public, pg_temp`.
- Avoid dynamic SQL (bind parameters only).
- `REVOKE EXECUTE ... FROM PUBLIC`.
- `GRANT EXECUTE` solely to `workplus_auth`.
- Pass live PostgreSQL recursion, ownership, and `FORCE RLS` tests.
