# BACHU — Decision Log (ADRs)

**Scope:** The significant architectural and product decisions, each with context, the choice, alternatives considered, why they were rejected, and consequences. This is the "show your work" record so a future team understands *why*, not just *what*. Format: lightweight ADR.

> Status values: **Accepted** · **Proposed** · **Superseded** · **Open** (decision deferred, tracked).

---

## ADR-001 — Event sourcing as the core
**Status:** Accepted
**Context:** BACHU must support real-time legibility ("watch the org"), full audit ("who decided what, why"), and replay (demo fallback, debugging, memory). 
**Decision:** Model the system as event-sourced with CQRS; the append-only event log is the source of truth, read models are projections. 
**Alternatives:** (a) Traditional CRUD with an audit table — **rejected**: audit becomes a parallel, drift-prone system; no replay; real-time is bolted on. (b) Event-driven without sourcing (events as notifications, CRUD as truth) — **rejected**: loses replay and the "log is truth" reliability property. 
**Consequences:** Read models are eventually consistent (added complexity), write amplification — accepted because audit + replay + realtime fall out of one mechanism. Outbox pattern required to avoid dual-write (`EVENT_BUS.md` §6).

## ADR-002 — Build a custom orchestration kernel (not CrewAI/AutoGen/LangGraph)
**Status:** Accepted
**Context:** The differentiators — persistent orgs, Org DNA, deliberation-as-primitive, institutional memory, event-native execution — are not first-class in existing frameworks. 
**Decision:** Build the BACHU Orchestration Kernel (actors + blackboard + event sourcing + DNA-governed deliberation). Borrow ideas (DAGs, conversable turns, role framing) but own the substrate. 
**Alternatives:** Adopt **LangGraph** as the engine — **rejected**: we'd reimplement DNA/departments/deliberation/memory/event-sourcing on top, inheriting an external dependency on the hottest path and capping our ceiling at its abstractions. **CrewAI/AutoGen** — **rejected**: ephemeral, no persistence/governance/memory model. 
**Consequences:** More to build/maintain; full control over the moat. Mitigated by keeping the kernel small and policy-driven. (`ORCHESTRATOR.md` §2.)

## ADR-003 — Python + FastAPI backend (MVP), defer polyglot
**Status:** Accepted
**Context:** Orchestration and AI logic live best in Python's ecosystem; a hackathon can't afford a polyglot split. 
**Decision:** FastAPI (async) hosts the API + kernel for MVP; a separate WS gateway (also Python) for realtime. 
**Alternatives:** Node/NestJS gateway + Python AI service — **rejected for MVP** (premature complexity); revisit when realtime/kernel are extracted. Go for the kernel — **rejected**: slower iteration, weaker AI ecosystem now. 
**Consequences:** Single-language velocity now; clear seam (the bus) to split later (`ARCHITECTURE.md` §4).

## ADR-004 — Postgres (+pgvector) as the single source of truth
**Status:** Accepted
**Context:** We need events, read models, vectors, and a knowledge graph. 
**Decision:** Use one Postgres (with pgvector) for all of it initially; Redis for hot/ephemeral state; object storage for blobs. 
**Alternatives:** Best-of-breed from day one (dedicated vector DB + graph DB + event store) — **rejected for MVP**: operational sprawl, fractured tenancy/transactions, slower to build. 
**Consequences:** Possible scale ceilings on vectors/graph; mitigated by `MemoryStore`/`GraphStore` interfaces enabling per-component extraction later (`DATABASE.md` §11).

## ADR-005 — Redis Streams as the MVP event bus
**Status:** Accepted
**Context:** Need at-least-once delivery + replay with minimal new infra. 
**Decision:** Redis Streams (consumer groups) for MVP; interface-isolated for a later NATS/Kafka swap. 
**Alternatives:** Kafka now — **rejected**: heavy ops for a hackathon. In-process only — **rejected**: no decoupling, no multi-consumer fan-out. 
**Consequences:** Lower throughput ceiling; acceptable because the durable log is Postgres, not Redis (`EVENT_BUS.md` §7).

## ADR-006 — WebSocket primary, SSE+REST fallback for realtime
**Status:** Accepted
**Context:** Need bidirectional realtime (interventions in, events out) and resilience on restrictive networks. 
**Decision:** WS primary; auto-degrade to SSE (events) + REST (interventions). 
**Alternatives:** SSE-only — **rejected**: clunky inbound path. Polling — **rejected**: not "alive." 
**Consequences:** A dedicated gateway service; resume via durable replay (`WEBSOCKET.md`).

## ADR-007 — Org DNA as structured, versioned, evolvable traits
**Status:** Accepted
**Context:** Orgs need heritable, tunable, auditable "culture/governance" that drives behavior org-wide and can evolve. 
**Decision:** Structured trait schema + free-text `values`, event-versioned, with bounded/reversible evolution and human-gated governance traits. 
**Alternatives:** Per-agent prompt behavior — **rejected**: inconsistent, unmaintainable, not evolvable/auditable. Free-text culture blob — **rejected**: not machine-actionable or boundable. 
**Consequences:** Some opinionated trait design; mitigated by a small, versioned, expandable trait set (`ORGANIZATION_DNA.md`).

## ADR-008 — Four-tier memory with curated writes
**Status:** Accepted
**Context:** Different recall needs (working/episodic/semantic/procedural); memory integrity is the moat and a security property. 
**Decision:** Four tiers; agents propose, reflection curates writes with provenance; hybrid retrieval. 
**Alternatives:** Single RAG store — **rejected**: conflates needs, poor decision/procedural recall, no provenance discipline. Long-context-as-memory — **rejected**: no persistence/compounding, costly, unauditable. 
**Consequences:** Reflection cost at mission end; clean, trustworthy reads (`MEMORY_ENGINE.md`).

## ADR-009 — Knowledge Graph alongside vectors (dual representation)
**Status:** Accepted
**Context:** Relationship/impact/decision-lineage queries are core and impossible with vectors alone. 
**Decision:** Maintain a provenance-tagged KG (Postgres relational graph MVP) populated from structured events; hybrid vector+graph retrieval; a Knowledge Map UI. 
**Alternatives:** Vectors only — **rejected** (no traversal). Graph DB from day one — **rejected for MVP** (ops overhead, second SoR). 
**Consequences:** Dual-write at reflection time; load-triggered graduation to a graph DB (`KNOWLEDGE_GRAPH.md`).

## ADR-010 — Modular monolith first, split along the bus seam
**Status:** Accepted
**Context:** 23 bounded contexts ≠ 23 services; distributed-systems tax is fatal pre-PMF. 
**Decision:** Few deployables (web, api+kernel, realtime); extract services (realtime, kernel, memory) only on metric triggers. 
**Alternatives:** Microservices from day one — **rejected**: complexity, slower iteration. 
**Consequences:** Single-process scaling limits early; the event bus makes extraction a deployment change, not a rewrite (`ARCHITECTURE.md` §4, `DEPLOYMENT.md` §8).

## ADR-011 — Tiered models, model-agnostic via adapter, Claude default
**Status:** Accepted
**Context:** Cost/latency vs. quality; enterprise wants vendor-independence. 
**Decision:** `ProviderAdapter` isolates providers; default tiers — Opus (reasoner) / Sonnet (worker) / Haiku (router); confidence-based escalation. 
**Alternatives:** One model for all roles — **rejected**: cost/quality mismatch. Hard-code one vendor — **rejected**: no leverage/redundancy. 
**Consequences:** Routing complexity + under-power risk; mitigated by escalation + Critic gates (`AI_ENGINE.md` §2–3).

## ADR-012 — Human gates on irreversible actions, regardless of autonomy
**Status:** Accepted
**Context:** Autonomy without oversight on irreversible actions is the biggest liability of agent systems. 
**Decision:** `external_comms`/`spend`/`data_delete`/`irreversible` are always human-gated; governance DNA traits require human approval to mutate; global kill switch. 
**Alternatives:** Fully autonomous with post-hoc review — **rejected**: unacceptable enterprise risk. 
**Consequences:** Some flows pause for humans; this is a feature (trust), not a bug (`SECURITY.md` §5, `ORGANIZATION_DNA.md` §4).

## ADR-013 — CQRS-style async API (commands return 202, observe over WS)
**Status:** Accepted
**Context:** A mission is a process, not a request/response. 
**Decision:** Mutating commands return `202` + a resource to observe over WS; queries read projections; idempotency keys on costly mutations. 
**Alternatives:** Synchronous REST that blocks until mission done — **rejected**: lies about the system, terrible UX, timeout-prone. 
**Consequences:** Clients must handle async + realtime; matches the product's true nature (`API_SPEC.md` §13).

---

## Open Decisions (deferred, tracked)

| ID | Question | Current lean | Decide by |
|---|---|---|---|
| **OPEN-1** | Pricing unit (per-org / seat / mission / outcome) | per-org + usage | Phase 1–2 (with usage data) |
| **OPEN-2** | Always-on vs. invoked orgs | invoked for MVP; always-on in Phase 2 | Phase 2 |
| **OPEN-3** | Default DNA evolution aggressiveness | conservative (low) | Phase 1 (tune with evidence) |
| **OPEN-4** | When to promote a fact into durable KG (first-seen vs. on-reuse) | on-reuse (higher precision) | Phase 1 |
| **OPEN-5** | Build vs. partner on connectors | partner/integrate; invest in BACHU-native tools | Phase 2 |
| **OPEN-6** | Per-org distillation/fine-tuning of frequent playbooks | revisit at data scale | Phase 4–5 |
| **OPEN-7** | Trust level for self-rated confidence (escalation/vote weight) | calibrate empirically; cap influence | Phase 1–2 |
| **OPEN-8** | Graph DB graduation trigger (load threshold) | define metric trigger | Phase 2 |

---

## How to add an ADR
1. Copy the template (Context / Decision / Alternatives / Consequences / Status).
2. Link from the relevant doc(s).
3. If it supersedes an earlier ADR, mark the old one **Superseded by ADR-NNN** (never delete — the reasoning trail is the point).
