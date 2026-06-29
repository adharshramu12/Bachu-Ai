# BACHU — Engineering Tasks (Phase 0 / Hackathon MVP)

**Scope:** A buildable backlog for the MVP defined in `ROADMAP.md` Phase 0. Organized into workstreams with dependencies, so a senior team could pick this up and parallelize. Estimates are relative (S/M/L), not promises.

> **Status legend:** ⬜ todo · 🟦 in progress · ✅ done · ⛔ blocked
> All tasks are ⬜ at spec time. This is the plan, not a progress report.

---

## Critical Path (the demo must hit these)

```
Event core ─► Kernel mission lifecycle ─► WS realtime ─► Live Mission View
        └─► Deliberation + vote ─► Checkpoint ─► Memory recall ─► Knowledge Map
```

Everything else supports this spine. If a task isn't on the path to the `DEMO.md` script, it's deferred.

---

## Workstream A — Foundations & Infra
- ⬜ **A1 (M)** Repo scaffold: monorepo (web + api), docker-compose (postgres+pgvector, redis), env/secrets wiring.
- ⬜ **A2 (S)** Postgres schema: `events` table (append-only, outbox flag), `projector_checkpoint`. *(→ `DATABASE.md` §2)*
- ⬜ **A3 (S)** Event model + `Event`/`BMP` types; idempotency + aggregate-version concurrency helper.
- ⬜ **A4 (M)** Bus abstraction + **Redis Streams** implementation; transactional **outbox relay**. *(→ `EVENT_BUS.md` §6–7)*
- ⬜ **A5 (S)** Provider adapter interface + **ClaudeAdapter** (stream + tool-use + token counting). *(→ `AI_ENGINE.md` §3)*
- ⬜ **A6 (S)** Observability baseline: structured logs, correlation IDs, LLM tracing hook (Langfuse).

## Workstream B — Orchestration Kernel (BOK)  *[heart; highest priority]*
- ⬜ **B1 (M)** Actor runtime (mailboxes, async scheduler, serial-per-actor). *(→ `ORCHESTRATOR.md` §3)*
- ⬜ **B2 (M)** Mission lifecycle state machine + emitted events. *(→ `ORCHESTRATOR.md` §4)*
- ⬜ **B3 (M)** Conductor: classify + plan (DAG) + map to departments (Haiku-tier). *(→ §4 SCOPING/PLANNING)*
- ⬜ **B4 (M)** Department + Role actors: hydrate context (layered prompt), execute structured turns. *(→ `AGENTS.md` §6, `AI_ENGINE.md` §4)*
- ⬜ **B5 (S)** Blackboard (Redis hash + durable snapshot) + `BlackboardUpdated` events.
- ⬜ **B6 (L)** **Deliberation engine**: propose→critique→revise→vote→decide; DNA voting policy + tiebreak ladder. *(→ `ORCHESTRATOR.md` §7)* **[demo-critical]**
- ⬜ **B7 (M)** Human intervention: checkpoint gates, resume, redirect (re-plan), veto. *(→ §8)* **[demo-critical]**
- ⬜ **B8 (S)** Tool calling as events + per-role allowlist; **web.search** + a safe **code sandbox** (restricted). *(→ §9, `SECURITY.md` §5)*
- ⬜ **B9 (S)** Budgets/limits: turn + cost caps, loop detection, soft-pause. *(→ §12)*
- ⬜ **B10 (S)** Structured-output validation + repair loop. *(→ §10)*

## Workstream C — Read Models & API
- ⬜ **C1 (M)** Projectors: `mission_view`, `decision_log`, `artifact`, `org_roster` (idempotent, replayable). *(→ `DATABASE.md` §3)*
- ⬜ **C2 (M)** REST API: orgs (found/fork/list/get), missions (start/get/timeline/cancel), interventions, dna, departments/roles, memory, knowledge. *(→ `API_SPEC.md`)*
- ⬜ **C3 (S)** Idempotency keys + RFC-7807 errors + cursor pagination.
- ⬜ **C4 (S)** Templates endpoint + seed DNA templates (lean-startup, enterprise-rigor, research-lab). *(→ `ORGANIZATION_DNA.md` §5)*

## Workstream D — Realtime
- ⬜ **D1 (M)** WS gateway: connect/auth/subscribe, room fan-out from bus. *(→ `WEBSOCKET.md` §3–4)*
- ⬜ **D2 (S)** Resume via `last_seq` durable replay; client dedupe; delta coalescing. *(→ §6, §8)*
- ⬜ **D3 (S)** Inbound interventions over WS → kernel commands (validated, idempotent). *(→ §5)*
- ⬜ **D4 (S)** Graceful degradation to SSE/poll + reconnect banner. *(→ §10)*

## Workstream E — Frontend (the experience)
- ⬜ **E1 (M)** App shell (Next.js + Tailwind + shadcn), routing, Zustand store + **client event reducer**. *(→ `UI_UX.md` §10)*
- ⬜ **E2 (S)** WS client + resume + optimistic interventions.
- ⬜ **E3 (L)** **Living Org Chart** (React Flow + Framer Motion): pulse/glow/spawn + message particles. *(→ `UI_UX.md` §3)* **[hero]**
- ⬜ **E4 (M)** Live Channels: streaming token render by intent; virtualized lists.
- ⬜ **E5 (M)** **Debate Panel**: positions, critiques, animated vote bar, decision + dissent. **[demo-critical]**
- ⬜ **E6 (S)** Checkpoint/intervention UI (approve/redirect/edit/veto) + cost meter. **[demo-critical]**
- ⬜ **E7 (M)** Found-an-org flow (DNA template picker + org assembling animation). *(→ `USER_FLOW.md` §3)*
- ⬜ **E8 (M)** **Knowledge Map** screen (graph view + node provenance panel). **[demo-critical]**
- ⬜ **E9 (S)** Artifact view + download; portfolio/home with living org cards.
- ⬜ **E10 (S)** Timeline scrubber (replay) + reduced-motion parity + a11y pass. *(→ `UI_UX.md` §11)*

## Workstream F — Memory & Knowledge
- ⬜ **F1 (M)** Memory tables + pgvector + hybrid retrieval (vector+keyword). *(→ `DATABASE.md` §5, `MEMORY_ENGINE.md` §4)*
- ⬜ **F2 (M)** **Reflection/Evolution step**: score → dedup → distill → ground → write (episodic/semantic/procedural). *(→ `MEMORY_ENGINE.md` §3, `AI_ENGINE.md` §9)* **[demo-critical: enables recall]**
- ⬜ **F3 (S)** Recall bundle assembly (scoped, ranked, budgeted) injected at staffing. *(→ §4)*
- ⬜ **F4 (M)** Knowledge Graph tables + construction from events + hybrid (vector+graph) query. *(→ `KNOWLEDGE_GRAPH.md` §4–6)*
- ⬜ **F5 (S)** DNA evolution: propose bounded deltas + changelog (auto for safe traits). *(→ `ORGANIZATION_DNA.md` §6)*

## Workstream G — Demo Hardening *(do not skip — see `DEMO.md`)*
- ⬜ **G1 (M)** **Golden seed org** pre-warmed with memory for the second-mission recall.
- ⬜ **G2 (L)** **Recorded fallback**: capture a full mission event log; deterministic replay mode. **[top safeguard]**
- ⬜ **G3 (S)** Preflight health-check panel (DB/Redis/WS/model connectivity).
- ⬜ **G4 (S)** Demo script rehearsal + reduced-motion/projector contrast check + reconnect test.

## Workstream H — Eval & Quality (lightweight for MVP)
- ⬜ **H1 (S)** Golden-mission replay harness in CI (deterministic, recorded responses). *(→ `AI_ENGINE.md` §8)*
- ⬜ **H2 (S)** Basic LLM-as-judge rubric for the deliverable (for the "quality improves" claim).

---

## Suggested Build Order (2-week sprint shape)

| Days | Focus |
|---|---|
| 1–2 | A1–A6 (infra, event core, bus, adapter) |
| 3–5 | B1–B5, C1–C2 (kernel spine + read models + API) — first mission completes headless |
| 5–7 | D1–D3, E1–E4 (realtime + see a mission run live) |
| 7–9 | B6–B7, E5–E6 (deliberation + checkpoints, the signature moments) |
| 9–11 | F1–F4, E8 (memory recall + Knowledge Map — the moat) |
| 11–12 | E7, E9–E10, F5 (found-flow, polish, DNA changelog) |
| 13–14 | G1–G4, H1–H2 (demo hardening + rehearsal) |

## Definition of Done (MVP)

- [ ] Found an org → run a mission → see ≥3 departments, ≥1 debate+vote, ≥1 checkpoint → deliver an artifact.
- [ ] Second related mission **visibly recalls** prior context (with sources).
- [ ] Knowledge Map shows the org's accumulated knowledge.
- [ ] Full mission is **replayable** from the event log (and usable as the demo fallback).
- [ ] No hard crash on the demo path; degrades gracefully.

## Risk Watch (engineering)

- **Deliberation cost/latency (B6)** — keep budgets tight; Haiku critic pre-pass; parallelize positions.
- **Org-chart perf (E3)** — cap nodes, GPU-only animations, virtualize channels.
- **Recall correctness (F2/F3)** — provenance + tight scoping; this *is* the demo's credibility.
- **Live-model flakiness (G2)** — recorded fallback is non-negotiable.
