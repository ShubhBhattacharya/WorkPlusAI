# WorkPlus AI — Database Schema

**Engine:** PostgreSQL 16+ (via SQLAlchemy 2 + Psycopg 3)  
**Migrations:** `0001_initial_schema` → `0002_task_updates_status_checks` (`head`)  
**Total Tables:** 16 (`1` tenant root + `1` global identity + `14` tenant-owned)

## 1. Common Conventions

- **Primary keys:** UUID (`Uuid(as_uuid=True)`, Python `uuid4` default in Phase 2A; native `UUID` on PostgreSQL). *Future optimization note: evaluate time-ordered UUIDv7 for high-volume append tables (`audit_logs`, `task_updates`, `notifications`) once PostgreSQL extensions or Python UUIDv7 support are standardized.*
- **Timestamps:** Timezone-aware `created_at` and `updated_at` (`TIMESTAMPTZ` on PostgreSQL, `CURRENT_TIMESTAMP` server default).
- **JSON fields:** Cross-dialect `JSONType` (`JSONB` on PostgreSQL, `JSON` on SQLite unit tests).
- **Enums:** Stored as `VARCHAR(32)` with explicit `CHECK` constraints (`ck_<table>_<column>`) for clean, reversible Alembic migrations.
- **Foreign key indexing:** Every foreign key column carries an explicit B-tree index (`ix_...`) to avoid sequential scans during joins and `ON DELETE CASCADE` operations.
- **Naming convention:** Deterministic SQLAlchemy `MetaData` naming (`pk_`, `fk_`, `uq_`, `ck_`, `ix_`).

## 2. Entity Relationship Summary

```mermaid
erDiagram
    organizations ||--o{ memberships : contains
    users ||--o{ memberships : holds
    organizations ||--o{ departments : contains
    departments ||--o{ memberships : groups
    organizations ||--o{ projects : contains
    departments ||--o{ projects : owns
    projects ||--o{ tasks : contains
    tasks ||--o{ task_updates : tracks
    organizations ||--o{ daily_reports : stores
    users ||--o{ daily_reports : submits
    organizations ||--o{ ai_analyses : stores
    ai_analyses ||--o{ recommendations : generates
    recommendations ||--o{ approvals : reviewed_by
    recommendations ||--o{ tasks : converted_to
    organizations ||--o{ notifications : delivers
    organizations ||--o{ audit_logs : records
    organizations ||--o{ website_scans : runs
    website_scans ||--o{ scan_findings : produces
    organizations ||--o{ integrations : configures
```

## 3. Table Catalog (16 Tables)

| # | Table | Scope | Key Columns & Constraints | Cascade / Delete Policy |
|---|---|---|---|---|
| 1 | `organizations` | Tenant root | `slug` UNIQUE indexed, `name`, `industry`, `size_band`, `is_active`, `settings` (JSONB) | Root record; cascades to tenant-owned child rows |
| 2 | `users` | Global identity | `email` UNIQUE indexed, `full_name`, `password_hash` (nullable until Phase 2B), `is_active`, `profile_metadata` | Cascades to `memberships`, `daily_reports`, `notifications`; `SET NULL` on historical actor/audit FKs |
| 3 | `memberships` | Tenant-owned | `organization_id`, `user_id`, `department_id`, `role` (`owner`/`admin`/`manager`/`team_leader`/`employee`), `status` (`invited`/`active`/`suspended`); UNIQUE `(organization_id, user_id)` | CASCADE on org/user; SET NULL on department |
| 4 | `departments` | Tenant-owned | `organization_id`, `name`, `description`, `lead_user_id`; UNIQUE `(organization_id, name)` | CASCADE on org; SET NULL on lead |
| 5 | `projects` | Tenant-owned | `organization_id`, `name`, `code`, `department_id`, `manager_user_id`, `status`, dates; UNIQUE `(organization_id, name)` | CASCADE on org; SET NULL on dept/manager |
| 6 | `tasks` | Tenant-owned | `organization_id`, `project_id`, `assignee_user_id`, `created_by_user_id`, `title`, `status`, `priority`, `due_date`, `source_recommendation_id` | CASCADE on org; SET NULL on project/users/source recommendation |
| 7 | `task_updates` | Tenant-owned | `organization_id`, `task_id`, `author_user_id`, `previous_status`, `new_status`, `comment` | CASCADE on org/task; SET NULL on author |
| 8 | `daily_reports` | Tenant-owned | `organization_id`, `user_id`, `project_id`, `report_date`, `source_type` (`form`/`ai_chat`), `status`, `completed_work`, `pending_work`, `blockers`, `raw_chat_transcript`; UNIQUE `(organization_id, user_id, report_date)` | CASCADE on org/user; SET NULL on project |
| 9 | `ai_analyses` | Tenant-owned | `organization_id`, `scope` (`individual`/`team`/`project`), `trigger_type`, `status`, subject FKs, `analysis_date`, `analysis_version`, `provider_name`, `model_name`, `summary`, `structured_output`, `evidence_refs`, `confidence` | CASCADE on org; SET NULL on optional subject refs |
| 10 | `recommendations` | Tenant-owned | `organization_id`, `analysis_id`, `project_id`, `suggested_assignee_user_id`, `title`, `reasoning`, `evidence_refs`, `suggested_priority`, `confidence`, `status` | CASCADE on org/analysis; SET NULL on project/assignee |
| 11 | `approvals` | Tenant-owned | `organization_id`, `recommendation_id`, `reviewer_user_id`, `decision`, `approval_mode` (`individual`/`bulk`), `bulk_batch_id`, `notes`, `decided_at` | CASCADE on org/recommendation; SET NULL on reviewer |
| 12 | `notifications` | Tenant-owned | `organization_id`, `recipient_user_id`, `notification_type`, `title`, `message`, `resource_type`, `resource_id`, `is_read`, `read_at` | CASCADE on org/recipient |
| 13 | `audit_logs` | Tenant-owned | `organization_id`, `actor_user_id`, `action`, `resource_type`, `resource_id`, `details` (JSONB), `ip_address` | CASCADE on org; SET NULL on actor (preserves history) |
| 14 | `website_scans` | Tenant-owned | `organization_id`, `project_id`, `requested_by_user_id`, `target_url`, `authorization_confirmed`, `status`, `summary`, timestamps | CASCADE on org; SET NULL on project/requester |
| 15 | `scan_findings` | Tenant-owned | `organization_id`, `scan_id`, `category`, `severity`, `title`, `description`, `recommendation`, `evidence` | CASCADE on org/scan |
| 16 | `integrations` | Tenant-owned | `organization_id`, `provider_key`, `display_name`, `category`, `status`, `config` (non-secret JSONB), `secret_ref`, `last_synced_at`; UNIQUE `(organization_id, provider_key)` | CASCADE on org |

## 4. Row-Level Security Scope

- **RLS Enabled & Forced on PostgreSQL (`0001_initial_schema`):** `organizations` (compares `id`) plus all 14 tenant-owned tables (compare `organization_id`) against `NULLIF(current_setting('app.current_organization_id', true), '')::uuid`.
- **Global table without direct `organization_id`:** `users` is shared across multiple memberships; all tenant reads of users must join through `memberships` (enforced by `UserRepository.get_by_id_in_tenant` and `list_by_tenant`).

## 5. Verification Notes

- **Verified on SQLite in-memory tests:** All 16 tables, indexes, foreign keys, unique constraints, cascades, lowercase enum mappings, and CRUD paths (`PRAGMA foreign_keys=ON`).
- **Verified live on PostgreSQL 16 (`postgres:16-alpine` via Docker Compose):**
  - `alembic upgrade head` (`0001_initial_schema` → `0002_task_updates_status_checks`), `alembic downgrade base`, and second `alembic upgrade head` (reversibility & repeatability).
  - Catalog audit confirmed 16 application tables (+ `alembic_version`), `0` missing FK indexes, `15` RLS policies enabled & forced, and `task_updates` status CHECK constraints (`ck_task_updates_previous_status`, `ck_task_updates_new_status`).
  - Live RLS isolation tests under non-superuser, non-`BYPASSRLS`, non-owner runtime role `workplus_app`.
- **Host note:** On this Windows machine, Windows Application Control blocks the host `psycopg_binary` DLL in `backend\.venv`; live PostgreSQL Python commands ran in a `python:3.12-slim` container on the `workplus_default` Docker network.
