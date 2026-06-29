# BACHU — Architecture

**Scope:** End-to-end production architecture, the technology choices behind it, and the trade-offs taken. Companion to `SYSTEM_DESIGN.md` (which goes deeper on data flow and component internals).

---

## 1. Architectural Tenets

1. **Org-first domain model.** Every layer is shaped around the Organization aggregate.
2. **Event-sourced core.** The append-only event log is the source of truth; read models are projections.
3. **Modular monolith → selective services.** Start as one deployable with clean module boundaries; extract only the orchestrator and realtime gateway when load demands it.
4. **Streaming everywhere.** Model → backend → client is a streaming pipeline, not request/response.
5. **Model-agnostic kernel.** A provider adapter isolates Claude/others; the kernel never imports a vendor SDK directly.
6. **Stateless compute, stateful stores.** Horizontal scale is trivial because workers hold no durable state.

## 2. The Big Picture

```
┌────────────────────────────────────────────────────────────────────────┐
│                              CLIENT (Browser)                            │
│  Next.js / React · org-chart canvas · live channels · decision log       │
│  Zustand store ← WS events · REST for commands · SSE fallback            │
└───────────────▲───────────────────────────────────────┬─────────────────┘
                │ WebSocket (events out, interventions in)│ HTTPS (commands)
┌───────────────┴─────────────────┐   ┌──────────────────▼─────────────────┐
│   REALTIME GATEWAY              │   │           API GATEWAY (REST)        │
│   - WS fan-out per org room     │   │  - auth, RBAC, validation           │
│   - backpressure / resume       │   │  - command intake (missions, orgs) │
│   - subscribes to Event Bus     │   │  - read-model queries               │
└───────────────▲─────────────────┘   └──────────────────┬─────────────────┘
                │  subscribe                               │ emit commands
                │                ┌────────────────────────▼─────────────────┐
                │                │            EVENT BUS (spine)              │
                └────────────────┤   Redis Streams (MVP) → NATS/Kafka       │
                                 │   topics: org.*, mission.*, dept.*, ...   │
                                 └───▲───────────────▲──────────────▲────────┘
                                     │ emit/consume  │              │
        ┌────────────────────────────┴───┐  ┌────────┴────────┐  ┌─┴───────────────┐
        │   BACHU ORCHESTRATION KERNEL    │  │  MEMORY ENGINE  │  │  KNOWLEDGE GRAPH │
        │   (BOK) — actors + blackboard   │  │  working/episodic│  │  entities/edges  │
        │   Conductor · Departments ·     │  │  semantic/proc.  │  │  provenance      │
        │   Roles · Deliberation · Tools  │  │  reflection      │  │                  │
        └──────────────┬──────────────────┘  └────────┬────────┘  └─────────┬────────┘
                       │ provider adapter              │                    │
        ┌──────────────▼───────────┐        ┌──────────▼──────────┐ ┌───────▼─────────┐
        │   MODEL PROVIDERS         │        │   POSTGRES + pgvector│ │   REDIS         │
        │   Claude Opus/Sonnet/Haiku│        │   event store, read  │ │   working mem,  │
        │   (+ pluggable others)    │        │   models, vectors, KG│ │   cache, queues │
        └───────────────────────────┘        └──────────────────────┘ └─────────────────┘
                       │
        ┌──────────────▼───────────┐
        │   TOOL SANDBOX            │  web fetch · code exec · connectors (gVisor/Firecracker)
        └───────────────────────────┘

         Cross-cutting: OpenTelemetry traces · LLM tracing (Langfuse) · structured logs · object storage (artifacts)
```

## 3. Layers

### 3.1 Frontend
- **Framework:** Next.js (App Router) + TypeScript + React.
- **Styling/UI:** Tailwind CSS + shadcn/ui (Radix primitives) for accessible, fast components.
- **Realtime state:** Zustand store hydrated by a WebSocket event reducer (events are applied to a client-side projection — same mental model as the server).
- **Visualization:** React Flow for the living org chart; Framer Motion for the "alive" micro-animations (pulsing nodes, message particles, typing indicators).
- **Data fetching:** TanStack Query for REST read models; WS for the live stream.
- **Why:** Next.js gives SSR for the marketing/dashboard shell and a first-class React canvas for the live experience; the ecosystem is the fastest path to a polished demo *and* a real product. **Trade-off:** Next.js server components + heavy client realtime requires discipline on the client/server boundary — mitigated by keeping the live org view a client island.

### 3.2 API Gateway (commands + read models)
- **Framework:** **FastAPI (Python, async)**.
- **Responsibilities:** authn/z, request validation (Pydantic), command intake (create org, start mission, post intervention), and serving read-model queries.
- **Why Python:** the orchestration and AI logic live in Python's strongest ecosystem; co-locating the command API avoids a polyglot split in the MVP. **Alternative considered:** Node/NestJS gateway in front of a Python AI service. **Rejected for MVP** — premature polyglot complexity; revisit when the realtime gateway is extracted.

### 3.3 Realtime Gateway
- **Tech:** dedicated **WebSocket service** (FastAPI/Starlette or a thin `uvicorn` worker) subscribing to the Event Bus and fanning out per-org "rooms." SSE offered as a fallback transport.
- **Why separate from the API:** WS connections are long-lived and have different scaling/deploy characteristics than stateless REST. Separation lets us scale fan-out independently. (Details in `WEBSOCKET.md`.)

### 3.4 BACHU Orchestration Kernel (BOK)
- The heart. Custom engine — **not** CrewAI/AutoGen/LangGraph. Actor model (departments/roles as actors with mailboxes) + blackboard (shared mission workspace) + event sourcing (every transition emitted). Full spec in `ORCHESTRATOR.md`.

### 3.5 AI Layer
- **Provider adapter** normalizes streaming, tool calls, and structured output across models. Defaults to Claude (Opus 4.8 / Sonnet 4.6 / Haiku 4.5) with tiered routing. Spec in `AI_ENGINE.md`.

### 3.6 Memory & Knowledge
- **Memory Engine:** working (Redis), episodic (event log + vectors), semantic (distilled facts), procedural (playbooks). Spec in `MEMORY_ENGINE.md`.
- **Knowledge Graph:** entities + edges with provenance, stored relationally (MVP) with a path to a graph DB. Spec in `KNOWLEDGE_GRAPH.md`.

### 3.7 Event Bus
- **MVP:** Redis Streams (consumer groups, at-least-once). **Scale:** NATS JetStream or Kafka. Spec in `EVENT_BUS.md`.

### 3.8 Data Stores
- **Postgres (+ pgvector):** event store, read-model projections, embeddings, knowledge graph (adjacency tables). One store, fewer moving parts. Spec in `DATABASE.md`.
- **Redis:** working memory, caching, queues, pub/sub, rate limiting.
- **Object storage (S3-compatible):** artifacts, large payloads, exports.

### 3.9 Tool Sandbox
- Isolated execution for web fetch, code run, and connectors. **gVisor/Firecracker microVMs** in production; restricted subprocess + network policy for MVP. Security in `SECURITY.md`.

### 3.10 Auth
- **MVP:** Clerk or Auth.js (hosted, fast). **Enterprise:** OIDC/SAML SSO, SCIM. Org-scoped RBAC throughout.

### 3.11 Observability
- **OpenTelemetry** traces across gateway → kernel → providers.
- **LLM tracing:** Langfuse (or Helicone) for prompt/response/cost/latency per agent turn.
- **Metrics:** Prometheus + Grafana. **Logs:** structured JSON, correlation IDs == mission/event IDs.

## 4. Why a Modular Monolith First

We deploy **one orchestration service + one realtime service + the gateway**, not 23 microservices. The 23 docs are *bounded contexts*, not deployment units.

- **Why:** A hackathon and an early product cannot afford distributed-systems tax (network failures, eventual consistency bugs, deploy choreography). Clean module boundaries inside one process give us 90% of the benefit at 10% of the cost.
- **Trade-off:** A single process can become a scaling/blast-radius bottleneck.
- **Mitigation / future:** The Event Bus boundary is the seam. Because modules already communicate via events, extracting the kernel, the realtime gateway, or the memory engine into separate services later is a deployment change, not a rewrite. (Strangler-fig path in `DEPLOYMENT.md`.)

## 5. Scaling Strategy (summary)

| Dimension | MVP | Scale move |
|---|---|---|
| Concurrent missions | In-process actor scheduler | Kernel workers behind a queue; shard by org_id |
| Realtime fan-out | Single WS node | Multiple WS nodes; Redis/NATS pub-sub backplane |
| Event bus | Redis Streams | NATS JetStream / Kafka, partitioned by org_id |
| DB | Single Postgres | Read replicas; partition events by org_id/time; offload vectors to dedicated store if needed |
| Model calls | Direct, tiered | Request coalescing, caching, provider pools, regional routing |
| Tool exec | Restricted subprocess | Firecracker pool, autoscaled |

Detailed scaling and capacity math in `SYSTEM_DESIGN.md` §Scaling and `DEPLOYMENT.md`.

## 6. Key Cross-Cutting Decisions (see `DECISIONS.md` for full ADRs)

- **ADR-001** Event sourcing as core — auditability + replay + real-time legibility justify the added read-model complexity.
- **ADR-002** Custom kernel over CrewAI/AutoGen/LangGraph — persistence, DNA, deliberation, and event-native design are not retrofittable.
- **ADR-003** Python FastAPI backend — AI ecosystem gravity wins for MVP; polyglot deferred.
- **ADR-004** Postgres+pgvector as the single source of truth — operational simplicity over best-of-breed sprawl.
- **ADR-005** Redis Streams as MVP bus — good-enough delivery semantics, zero new infra (Redis already present).
