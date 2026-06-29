# BACHU — Deployment & Operations

**Scope:** Environments, topology, CI/CD, infrastructure choices, observability, scaling operations, and the path from hackathon to production. Architecture rationale in `ARCHITECTURE.md`; scaling math in `SYSTEM_DESIGN.md`.

---

## 1. Deployment Philosophy

1. **Hackathon-fast, production-shaped.** The MVP deploys in hours on managed services but uses boundaries (event bus, adapters) that scale without a rewrite.
2. **Modular monolith → selective services.** Deploy few units; split along the event-bus seam only when load demands (`ARCHITECTURE.md` §4).
3. **Stateless compute, managed state.** Compute scales horizontally; durable state lives in managed Postgres/Redis/object storage.
4. **Everything reproducible from the event log.** DR and migrations lean on replay.

## 2. Service Topology

| Unit | Type | MVP host | Scale host |
|---|---|---|---|
| **Web (Next.js)** | Stateless | Vercel | Vercel / CDN + container |
| **API Gateway (FastAPI)** | Stateless | Railway/Render/Fly | K8s deployment + HPA |
| **Realtime Gateway (WS)** | Long-lived conns | Fly.io (sticky) | K8s + sticky LB + pub-sub backplane |
| **Orchestration Kernel (BOK)** | Worker | Same node as API (MVP) | K8s workers, org-sharded, queue-fed |
| **Reflection/Memory worker** | Async worker | Same process (MVP) | Separate worker pool |
| **Tool sandbox** | Isolated exec | Restricted subprocess | Firecracker/gVisor pool, autoscaled |
| **Postgres (+pgvector)** | Stateful | Managed (Supabase/Neon/RDS) | RDS/Cloud SQL + read replicas + partitioning |
| **Redis** | Stateful | Managed (Upstash/Redis Cloud) | Clustered Redis / NATS for bus |
| **Object storage** | Blobs | S3/R2 | S3/R2 + lifecycle policies |

**MVP collapse:** for the hackathon, API + Kernel + Reflection run in **one container**; Web on Vercel; managed Postgres + Redis; a single Realtime node. Three deployables total.

## 3. Environments

```
local        docker-compose: postgres+pgvector, redis, api, web, mock/real model provider
preview      ephemeral per-PR (Vercel preview + a disposable backend) for demos/QA
staging      production-like; golden-mission CI gate runs here; load tests
production   multi-AZ managed stores; autoscaled stateless compute; observability wired
```

- **Config:** 12-factor env vars; secrets from a secrets manager (never in images). Model provider keys, DB URLs, JWT secrets all injected.
- **Feature flags** for risky paths (DNA auto-evolution, new tools) — ship dark, enable gradually.

## 4. CI/CD

```
PR ──► CI:
        • lint + typecheck (mypy/ts) + unit tests
        • golden-mission replay (deterministic, recorded model responses) — quality regression gate
        • security: SAST, dependency/secret scan, container scan
        • build images (signed) + Vercel preview
   ──► merge to main ──► deploy to staging (auto) ──► smoke + load tests
   ──► manual promote ──► production (blue/green or canary)
```

- **Golden-mission gate:** prompt/template/kernel changes must not regress recorded mission scores beyond threshold (`AI_ENGINE.md` §8). This is our equivalent of "don't merge if tests fail," adapted for an AI system.
- **DB migrations:** expand-then-contract, online index builds; read-model changes deploy via **replay** (no downtime).
- **Rollbacks:** blue/green for instant revert; DNA/feature changes are flag-gated and reversible.

## 5. Infrastructure as Code

- **Terraform** for cloud resources (DB, Redis, object storage, networking, IAM).
- **Containers** (Docker) for all services; **K8s** (Helm) at scale; managed PaaS (Fly/Railway/Render) for MVP.
- **Reproducible local** via docker-compose mirroring prod service boundaries.

## 6. Observability (operate what we ship)

- **Tracing:** OpenTelemetry spans across web → API → kernel → provider → tools; trace IDs == correlation IDs == mission IDs (one ID to follow anything).
- **LLM tracing:** Langfuse/Helicone — per-turn prompt, response, tokens, cost, latency, model, role, mission. Powers cost dashboards + evals.
- **Metrics (Prometheus/Grafana):** mission throughput, latency (first-token, full), cost/mission, deliberation rates, consumer lag, WS connections, error rates.
- **Logs:** structured JSON, correlated by mission/event ID; PII-scrubbed.
- **Alerting:** spend spikes, consumer lag, dead-letter growth, error-rate SLO burn, provider degradation.
- **Dashboards:** "Org Operations" (live missions, cost, queue depth) + "AI Quality" (golden-mission scores, judge ratings, drift).

## 7. SLOs

| SLO | Target |
|---|---|
| Command/Query API availability | 99.9% |
| Realtime delivery (degrades, never blocks mission) | 99.5% |
| Mission completion (non-error) | ≥ 98% of valid missions |
| First streamed token | P50 < 2s |
| Checkpoint round-trip (excl. human think) | P95 < 1s |
| Event durability (data loss) | 0 (event store is SoR + PITR) |

## 8. Scaling Operations (the runbook order)

1. **Vertical**: bigger API/kernel node; managed DB/Redis tiers.
2. **Split realtime**: extract WS gateway; add Redis/NATS pub-sub backplane.
3. **Split kernel**: kernel workers behind a queue, **sharded by `org_id`**; reflection on its own pool.
4. **Bus upgrade**: Redis Streams → NATS JetStream/Kafka, partitioned by `org_id`.
5. **DB scale**: read replicas for projections; partition `events` by `(org_id, month)`; move vectors to a dedicated store if pgvector saturates.
6. **Multi-region**: region-pinned orgs (data residency); event log is the replication unit.
7. **Tool tier**: Firecracker pool autoscaled independently of the data plane.

Each step is unlocked by a **metric trigger** (e.g., split kernel when single-node mission concurrency saturation > 70% sustained), not a guess.

## 9. Cost Management in Production

- **Model spend** is the dominant cost: controlled via tiering, caching, budgets, early-stop (`AI_ENGINE.md` §7), and surfaced per org for billing/limits.
- **Infra** autoscaled to load; sandboxes are ephemeral and scale-to-zero; cold storage for old artifacts/events.
- **Budget guardrails** at org and platform level with alerts and hard caps.

## 10. Disaster Recovery

- **Backups:** Postgres PITR (WAL) + nightly logical dumps; object storage versioning; Redis is disposable.
- **Recovery:** restore Postgres → outbox relay re-publishes events → projectors + realtime rebuild → resume. RPO ≈ minutes, RTO target < 1h.
- **DR drills** quarterly: restore to a clean environment and replay to verify integrity.

## 11. Hackathon Deployment Checklist (pragmatic)

- [ ] Web on Vercel; backend (API+Kernel) one container on Fly/Railway; Realtime single node.
- [ ] Managed Postgres+pgvector (Neon/Supabase) + managed Redis (Upstash).
- [ ] Model keys + JWT secret in env; budgets capped low; tools limited to web.search + a safe code sandbox.
- [ ] **Golden demo seed** loaded (a pre-warmed org with memory) + **recorded fallback run** if live models fail (`DEMO.md`).
- [ ] Health checks + a status banner; reconnect tested; reduced-motion verified.
- [ ] One-command local `docker-compose up` for judges/teammates.

## 12. Rationale & Trade-offs

- **Managed services for MVP**: trades cost/control for speed and reliability under demo pressure. **Right call** early.
- **Monolith-first**: avoids distributed-systems tax before product-market fit; the bus seam preserves the split path.
- **Replay-based DR/migrations**: leans hard on event sourcing; **worth it** — it collapses backup, migration, and audit into one mechanism.
- **`org_id` sharding** as the universal scale axis: keeps tenant isolation and scaling aligned — one partitioning concept everywhere.
