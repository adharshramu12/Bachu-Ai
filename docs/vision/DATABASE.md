# BACHU — Database Design

**Scope:** The persistence model — the event store (source of truth), read-model projections, memory/vector tables, the knowledge graph tables, and Redis usage. Tech and rationale in `ARCHITECTURE.md`; consistency model in `SYSTEM_DESIGN.md` §2.

---

## 1. Storage Map

| Store | Holds | Why |
|---|---|---|
| **Postgres** | Event store (truth), read models, memory, vectors (pgvector), knowledge graph | One transactional store → simple ops, unified tenancy, ACID where it matters |
| **Redis** | Working memory, recall cache, queues, pub-sub (Streams = MVP bus), rate limits, presence | Sub-ms hot path; ephemeral by design |
| **Object storage (S3-compatible)** | Artifacts, large tool outputs, exports | Cheap, durable blob storage; keep big payloads out of Postgres |

**Principle:** Postgres is the **system of record**; Redis is **disposable**; object storage is for **blobs**. Everything reconstructs from Postgres.

## 2. The Event Store (source of truth)

```sql
CREATE TABLE events (
  seq            BIGSERIAL PRIMARY KEY,          -- global high-water mark (publish cursor)
  event_id       UUID NOT NULL UNIQUE,           -- idempotency key
  type           TEXT NOT NULL,
  org_id         UUID NOT NULL,                  -- tenancy + partition key
  mission_id     UUID,
  aggregate_type TEXT NOT NULL,
  aggregate_id   UUID NOT NULL,
  aggregate_version INT NOT NULL,                -- optimistic concurrency
  actor          JSONB NOT NULL,
  payload        JSONB NOT NULL,
  causation_id   UUID,
  correlation_id UUID,
  schema_version INT NOT NULL DEFAULT 1,
  ts             TIMESTAMPTZ NOT NULL DEFAULT now(),
  published      BOOLEAN NOT NULL DEFAULT false, -- outbox flag
  UNIQUE (aggregate_type, aggregate_id, aggregate_version)  -- enforces per-aggregate ordering
);
CREATE INDEX ON events (org_id, ts);
CREATE INDEX ON events (correlation_id);
CREATE INDEX ON events (published) WHERE published = false;   -- outbox relay scan
```

- **Append-only.** No updates/deletes (except compliance purge, which is itself recorded).
- **Optimistic concurrency:** the `UNIQUE(aggregate_type, aggregate_id, aggregate_version)` constraint makes a stale append fail → retry. This is how we prevent lost updates without locks.
- **Outbox:** `published` flag + the partial index drive the transactional outbox relay (`EVENT_BUS.md` §6).
- **Partitioning (scale):** partition by `(org_id, month)` when volume grows; `seq` stays globally unique per partitioned setup via a sequence.

## 3. Read Models (projections)

Denormalized, rebuildable views maintained by projectors. Examples:

```sql
-- Live mission view (drives the main UI)
CREATE TABLE mission_view (
  mission_id   UUID PRIMARY KEY,
  org_id       UUID NOT NULL,
  state        TEXT NOT NULL,               -- CREATED…CLOSED
  goal         TEXT,
  plan         JSONB,                        -- DAG snapshot
  departments  JSONB,                        -- active depts + status (for org chart)
  cost_usd     NUMERIC(12,4) DEFAULT 0,
  budget_usd   NUMERIC(12,4),
  last_seq     BIGINT NOT NULL,             -- projector checkpoint / client resume hint
  updated_at   TIMESTAMPTZ NOT NULL
);

CREATE TABLE decision_log (
  decision_id  UUID PRIMARY KEY,
  mission_id   UUID NOT NULL,
  org_id       UUID NOT NULL,
  question     TEXT, options JSONB, tally JSONB, decision JSONB,
  dissent      JSONB, transcript_ref UUID,    -- → events/object storage
  decided_at   TIMESTAMPTZ
);

CREATE TABLE artifact (
  artifact_id  UUID PRIMARY KEY,
  mission_id   UUID NOT NULL, org_id UUID NOT NULL,
  kind         TEXT, title TEXT, blob_uri TEXT,  -- blob in object storage
  produced_by  TEXT, version INT, created_at TIMESTAMPTZ
);

CREATE TABLE projector_checkpoint (
  projector    TEXT PRIMARY KEY,
  last_seq     BIGINT NOT NULL
);
```

- **Rebuildable:** drop and replay from `events` to reconstruct any read model (DR + migration story).
- **Idempotent writes:** projectors upsert keyed by aggregate version / event_id.

## 4. Organization & Configuration Tables

These are also event-projected, but maintained as current-state tables for fast reads:

```sql
CREATE TABLE organization (
  org_id UUID PRIMARY KEY, owner_user_id UUID, name TEXT,
  dna_version INT, created_at TIMESTAMPTZ, lineage JSONB  -- forked_from etc.
);

CREATE TABLE dna_version (
  org_id UUID, version INT, traits JSONB, values JSONB,
  voting_policy TEXT, checkpoint_policy JSONB, rationale TEXT,
  created_at TIMESTAMPTZ, PRIMARY KEY (org_id, version)
);

CREATE TABLE department (
  department_id UUID PRIMARY KEY, org_id UUID, name TEXT,
  charter TEXT, chair_role_id UUID, spawn_policy TEXT
);

CREATE TABLE role (
  role_id UUID PRIMARY KEY, org_id UUID, department_id UUID,
  title TEXT, archetype TEXT, expertise JSONB, voice TEXT,
  seniority REAL, model_tier TEXT, tools JSONB, system_seed TEXT,
  reputation JSONB   -- rolling KPI performance
);
```

## 5. Memory Tables (+ pgvector)

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE memory (
  memory_id   UUID PRIMARY KEY,
  org_id      UUID NOT NULL,
  tier        TEXT NOT NULL,             -- episodic | semantic | procedural
  content     TEXT NOT NULL,
  summary     TEXT,
  embedding   VECTOR(1536),              -- model-versioned
  importance  REAL DEFAULT 0.5,
  confidence  REAL DEFAULT 0.5,
  provenance  JSONB,                     -- event_ids, mission_id, sources
  supersedes  UUID,                      -- contradiction lineage
  last_used   TIMESTAMPTZ,
  created_at  TIMESTAMPTZ NOT NULL,
  archived    BOOLEAN DEFAULT false
);
CREATE INDEX ON memory USING ivfflat (embedding vector_cosine_ops);   -- ANN search
CREATE INDEX ON memory (org_id, tier);
-- Hybrid retrieval also uses a tsvector/BM25 index on content for keyword search.
```

- **Tenancy:** every query filters `org_id`. Composite indexes lead with `org_id`.
- **Hybrid retrieval:** vector (ivfflat) + keyword (GIN tsvector) + graph expansion (§6). See `MEMORY_ENGINE.md` §4.
- **Embedding versioning:** store the embedding model id; re-embed lazily on upgrade.

## 6. Knowledge Graph Tables

```sql
CREATE TABLE kg_node (
  id UUID PRIMARY KEY, org_id UUID NOT NULL, type TEXT NOT NULL,
  label TEXT, props JSONB, embedding VECTOR(1536),
  confidence REAL, provenance JSONB, created_at TIMESTAMPTZ, archived BOOLEAN DEFAULT false
);
CREATE TABLE kg_edge (
  id UUID PRIMARY KEY, org_id UUID NOT NULL, src UUID NOT NULL, dst UUID NOT NULL,
  type TEXT NOT NULL, props JSONB, confidence REAL, provenance JSONB, created_at TIMESTAMPTZ
);
CREATE INDEX ON kg_edge (org_id, src, type);
CREATE INDEX ON kg_edge (org_id, dst, type);
CREATE INDEX ON kg_node USING ivfflat (embedding vector_cosine_ops);
```

- Traversal via **recursive CTEs** bounded by depth + a node budget.
- Same `org_id` tenancy discipline. Scale path: dedicated graph DB behind the `GraphStore` interface (`KNOWLEDGE_GRAPH.md` §4).

## 7. Redis Usage

| Key pattern | Purpose | TTL |
|---|---|---|
| `wm:{mission_id}` (hash) | Working memory / blackboard cache | mission TTL |
| `recall:{hash}` | Cached recall bundles | minutes |
| `stream:org.{org}.mission.{mid}` | Event stream (MVP bus) | retention window |
| `presence:{mission_id}` (set) | Who's watching | live |
| `rate:{user_id}` | Rate limiting (token bucket) | rolling |
| `lock:{aggregate_id}` | Optional advisory locks | short |

Redis holds **nothing irreplaceable** — flushing it loses only caches/working state, all reconstructable from Postgres.

## 8. Multi-Tenancy & Isolation

- **`org_id` on every row**, leading every composite index, enforced in every query by the data-access layer (not left to ad-hoc SQL).
- **Row-Level Security (RLS)** in Postgres as defense-in-depth: policies bind queries to the authenticated `org_id`/membership.
- **Per-tenant encryption keys** for sensitive fields (envelope encryption) at the enterprise tier (`SECURITY.md`).

## 9. Migrations & Schema Evolution

- **Read models:** evolve freely — add a new projection, replay events, swap reads (zero downtime).
- **Event schemas:** versioned (`schema_version`); **upcasters** transform old events on read/replay. We never rewrite history.
- **DDL:** managed migrations (e.g., Alembic), expand-then-contract pattern, online index builds.

## 10. Backup, Retention, DR

- **Postgres:** PITR (WAL archiving) + nightly logical backups. The event store is the crown jewel — replicate it.
- **DR drill:** restore Postgres → outbox relay re-publishes → projectors + realtime rebuild. RPO ≈ minutes, RTO target ≈ <1h.
- **Retention:** events retained indefinitely (audit) with cold-tier archival of old partitions; object storage lifecycle policies for stale artifacts.
- **Right to forget:** compliance purge removes/anonymizes an org's PII across tables + blobs, recording a `DataPurged` audit event.

## 11. Trade-offs

- **Postgres-for-everything** (events + read models + vectors + graph). **Trade-off:** not best-of-breed for vectors/graph at extreme scale. **Why:** operational simplicity, unified tenancy/transactions, and a clean per-interface upgrade path far outweigh premature specialization for MVP and early product.
- **Event store + projections** = more write amplification than a CRUD schema. **Accepted** — audit, replay, and real-time legibility are core requirements, not nice-to-haves.
