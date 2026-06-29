# BACHU — Engineering Specification

> **The First Living Organization Platform.**
> You don't build an agent. You found an organization that thinks, debates, remembers, and evolves.

This `docs/` directory is the complete engineering specification for BACHU. It is written so that a senior team could build the system **from the documentation alone**. No implementation code lives here by design — this is the blueprint that precedes it.

---

## How to Read This Spec

**Start here (the "why"):**
1. [`VISION.md`](VISION.md) — the thesis, the category, the 5-year picture.
2. [`PRD.md`](PRD.md) — problem, users, scope, competition, metrics, risks.

**The system (the "how"):**
3. [`ARCHITECTURE.md`](ARCHITECTURE.md) — the macro picture and every tech choice.
4. [`SYSTEM_DESIGN.md`](SYSTEM_DESIGN.md) — data flow, consistency, concurrency, failure, capacity.
5. [`ORCHESTRATOR.md`](ORCHESTRATOR.md) — **the heart**: the custom BACHU Orchestration Kernel.
6. [`AI_ENGINE.md`](AI_ENGINE.md) — model strategy, prompting, streaming, evolution loop.
7. [`AGENTS.md`](AGENTS.md) — roles & departments (the leaves of the org).

**The differentiators (the moat):**
8. [`ORGANIZATION_DNA.md`](ORGANIZATION_DNA.md) — the heritable, evolving org genome.
9. [`MEMORY_ENGINE.md`](MEMORY_ENGINE.md) — four-tier institutional memory.
10. [`KNOWLEDGE_GRAPH.md`](KNOWLEDGE_GRAPH.md) — entities, relationships, the Knowledge Map.

**The substrate (realtime & data):**
11. [`EVENT_BUS.md`](EVENT_BUS.md) — the event-sourced spine.
12. [`WEBSOCKET.md`](WEBSOCKET.md) — the realtime / intervention layer.
13. [`DATABASE.md`](DATABASE.md) — event store, projections, vectors, graph, Redis.
14. [`API_SPEC.md`](API_SPEC.md) — REST + WebSocket contract.

**The experience:**
15. [`USER_FLOW.md`](USER_FLOW.md) — the journeys.
16. [`UI_UX.md`](UI_UX.md) — the living "mission-control" interface.

**Operating it & shipping it:**
17. [`SECURITY.md`](SECURITY.md) — threat model, tenancy, governance, compliance.
18. [`DEPLOYMENT.md`](DEPLOYMENT.md) — environments, CI/CD, scaling, DR.
19. [`ROADMAP.md`](ROADMAP.md) — hackathon → product → enterprise → platform.
20. [`DEMO.md`](DEMO.md) — the 4-minute "new category" demo + safeguards.
21. [`TASKS.md`](TASKS.md) — Phase 0 buildable backlog with a sprint shape.
22. [`DECISIONS.md`](DECISIONS.md) — ADRs: every major choice, justified.

---

## The Idea in One Diagram

```
You ──found──► ORGANIZATION ──give──► MISSION
                  │ DNA (culture/governance, evolving)
                  │ Departments → Roles (agents)
                  │ Memory (4 tiers) + Knowledge Graph
                  ▼
        BACHU ORCHESTRATION KERNEL
        plan → staff → execute → DEBATE+VOTE → checkpoint(you) → synthesize → deliver → EVOLVE
                  │  (every step is an event)
                  ▼
        You WATCH it happen live, GOVERN it, and it gets BETTER next mission.
```

## The Five Claims (and where each is proven)

| Claim | Proven in |
|---|---|
| Organizations **think** | `ORCHESTRATOR.md`, `AGENTS.md`, `AI_ENGINE.md` |
| Organizations **collaborate** | `ORCHESTRATOR.md` §5–6, `EVENT_BUS.md` |
| Organizations **debate** | `ORCHESTRATOR.md` §7, `UI_UX.md` §4 |
| Organizations **remember** | `MEMORY_ENGINE.md`, `KNOWLEDGE_GRAPH.md` |
| Organizations **evolve** | `ORGANIZATION_DNA.md` §6, `AI_ENGINE.md` §9 |

## Core Architectural Bets (full reasoning in `DECISIONS.md`)

- **Event sourcing** is the core → real-time legibility + audit + replay from one mechanism.
- **A custom kernel**, not CrewAI/AutoGen/LangGraph → the differentiators aren't retrofittable.
- **Org DNA + institutional memory** → the compounding, non-cloneable moat.
- **Modular monolith**, split along the bus seam → ship fast without a future rewrite.
- **Governance by construction** (audit, RBAC, human gates on irreversible actions) → enterprise-ready from V1.

---

*Status: Draft v1 · Spec only — implementation is the next phase, on instruction.*
