# Database — Foundation

Supabase **Postgres is the only database system**. This documents the foundation
schema as built. Target-state data architecture: [vision/DATABASE.md](vision/DATABASE.md).

## Conventions (apply to every table)

- **UUID primary keys** — `id uuid default gen_random_uuid()` (pgcrypto).
- **Timestamps** — `created_at`, `updated_at` (`timestamptz`, default `now()`,
  `updated_at` bumped on update).
- **Soft delete** — `deleted_at timestamptz null` on entities that should be
  recoverable; repositories exclude `deleted_at is not null`. (Omitted on
  append-only `events` and on join/edge tables.)
- **Organization scoping** — every domain table carries `organization_id` with a
  FK to `organizations(id) on delete cascade`, indexed.
- **Constraint naming convention** (in `app/db/base.py`) so Alembic autogenerate
  is deterministic (`pk_*`, `fk_*`, `ix_*`, `uq_*`).

These are implemented once as mixins (`app/db/mixins.py`) and composed by models.

## Tables

| Table                   | Purpose                                                           | Notable columns                                                                |
| ----------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| `users`                 | Local profile / ownership anchor (Supabase Auth integrates later) | `email` (unique), `display_name`                                               |
| `organizations`         | Root tenant aggregate                                             | `owner_id→users`, `name`, `slug` (unique), `description`, `status`             |
| `organization_settings` | 1:1 settings bag per org                                          | `organization_id` (unique), `settings jsonb`                                   |
| `departments`           | Functional unit (structure only)                                  | `organization_id`, `name`, `charter`                                           |
| `missions`              | A goal given to an org (no execution yet)                         | `organization_id`, `title`, `goal`, `status`                                   |
| `events`                | Append-only event record (shape placeholder)                      | `organization_id`, `mission_id?`, `type`, `payload jsonb`                      |
| `memories`              | Org memory record (no vectors yet)                                | `organization_id`, `mission_id?`, `tier`, `content`                            |
| `knowledge_nodes`       | KG node (structure only)                                          | `organization_id`, `type`, `label`, `props jsonb`                              |
| `knowledge_edges`       | KG edge (structure only)                                          | `organization_id`, `src_id`, `dst_id`, `type`, `props jsonb`                   |
| `files`                 | Supabase Storage object metadata                                  | `organization_id`, `bucket`, `path`, `mime_type`, `size_bytes`, `uploaded_by?` |

### Relationships (FKs)

```
users ─1:N─ organizations(owner_id, on delete set null)
organizations ─1:1─ organization_settings (cascade)
organizations ─1:N─ departments | missions | events | memories | knowledge_nodes | knowledge_edges | files (cascade)
missions ─1:N─ events (cascade) | memories (set null)
knowledge_nodes ─1:N─ knowledge_edges(src_id, dst_id) (cascade)
users ─1:N─ files(uploaded_by, set null)
```

## Migrations

- Async Alembic (`alembic/env.py`) reads `DATABASE_URL` from typed settings.
- `alembic/versions/0001_initial.py` creates the full foundation schema and
  `CREATE EXTENSION IF NOT EXISTS pgcrypto` (for `gen_random_uuid()`).
- Index/constraint names match the metadata naming convention, so a later
  `alembic revision --autogenerate` against the models yields an **empty diff**.

```bash
pnpm api:migrate                       # alembic upgrade head
cd apps/api && alembic revision --autogenerate -m "add X"   # future changes
```

## Prepared-but-not-implemented

- **pgvector:** the `memories` table intentionally has **no `embedding` column**
  yet — adding pgvector + the column is a future migration. Local Postgres uses
  the `pgvector/pgvector` image so the extension is available when needed.
- **RLS:** the schema is RLS-ready (consistent `organization_id` scoping). No
  policies are enabled yet; auth + RLS land with the AI/multi-tenant phase.
- **Event sourcing:** `events` is a forward-compatible shape, not yet a sourced
  log (no projections/bus). See [vision/EVENT_BUS.md](vision/EVENT_BUS.md).

## Why one Postgres for everything

Operational simplicity, unified tenancy/transactions, and a clean upgrade path
(pgvector for memory, recursive CTEs for the graph) — all without adding a second
data system. This matches the directive: **Supabase Postgres only**.
