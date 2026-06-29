# BACHU — Product Requirements Document (PRD)

**Status:** Draft v1 · **Owner:** Founding Team · **Last updated:** 2026-06-28

---

## 1. Problem

Knowledge work inside organizations is **multi-role, multi-step, stateful, and political** — it requires specialists who debate, defer to expertise, remember prior decisions, and improve. Today's AI tooling addresses none of that shape:

- **Single agents / copilots** collapse all roles into one context. They have no division of labor, no dissent, no durable memory beyond a window.
- **Multi-agent frameworks** (CrewAI, AutoGen, LangGraph) model a *task graph that dies on completion*. There is no persistent organization, no institutional memory, no governance, and no human-legible real-time view.
- **The result:** users get plausible one-shot output with no accountability trail, no improvement curve, and no way to own a *function* rather than a *task*.

**Core unmet need:** *"I want to stand up a team that owns this function, that I can watch work, that I can govern, and that gets better over time."*

## 2. Target Users

### Primary (initial wedge)
- **Technical founders & small teams** who need a function (e.g., "growth," "research," "back-office ops") they can't yet staff. High tolerance for new paradigms; need leverage.

### Secondary (expansion)
- **Enterprise function owners** (Head of Support, Head of Research, VP Eng) who want an auditable, governed autonomous team for a bounded workflow.
- **Agencies / consultancies** who want to clone a high-performing "org" across clients.

### Tertiary (platform)
- **Developers** building vertical org templates on the BACHU marketplace.

## 3. Jobs To Be Done

1. *When I have a fuzzy, multi-disciplinary goal,* **stand up an organization** that decomposes and owns it — so I don't have to micromanage steps.
2. *When the org is working,* **watch and understand it in real time** — so I trust and can intervene.
3. *When the org makes a decision,* **see who argued what and why** — so it's auditable.
4. *When I run the org again,* **have it remember and improve** — so my investment compounds.
5. *When something matters,* **gate it behind my approval** — so autonomy never becomes liability.

## 4. Product Pillars → Capabilities

| Pillar | Capability | Doc |
|---|---|---|
| **Found** | Create org from DNA template or from scratch; define departments/roles | `ORGANIZATION_DNA.md`, `AGENTS.md` |
| **Operate** | Give a mission; org plans, staffs, executes, deliberates, delivers | `ORCHESTRATOR.md` |
| **Witness** | Real-time org view: org chart, live channels, decision log, artifacts | `UI_UX.md`, `WEBSOCKET.md` |
| **Govern** | Human checkpoints, veto, intervention, RBAC, full audit | `SECURITY.md`, `EVENT_BUS.md` |
| **Remember** | Multi-tier memory + knowledge graph; cross-mission recall | `MEMORY_ENGINE.md`, `KNOWLEDGE_GRAPH.md` |
| **Evolve** | Post-mission reflection mutates memory and tunes DNA | `AI_ENGINE.md` §Evolution |

## 5. Scope

### MVP (Hackathon) — must ship
- Create an org (pick DNA template + auto-suggested departments).
- Submit a mission; live execution across ≥3 departments with visible debate + a vote.
- Real-time UI: animated org chart, live message channels, decision log, artifact panel.
- One human checkpoint (approve/redirect).
- Persistent memory: re-running a similar mission visibly recalls prior context.
- One downloadable artifact (the mission deliverable).

### V1 (Post-hackathon, 0→1 product)
- Org persistence + dashboard of multiple orgs.
- Knowledge graph browser.
- Tool/integration framework (web, code exec, connectors).
- Auth + multi-tenant + RBAC.
- DNA evolution visible across missions.

### Out of scope (explicitly)
- Mobile native apps (responsive web only).
- On-prem deployment (cloud-first; revisit for enterprise).
- Fine-tuning custom models (we orchestrate frontier models).
- A general agent marketplace (we do *org* templates, later).

## 6. Enterprise Value

- **Owns a function, not a task** → measurable headcount leverage.
- **Auditable by construction** → event-sourced log answers "who decided what, when, why" for compliance.
- **Governed autonomy** → checkpoints + RBAC + veto satisfy risk/legal.
- **Compounding ROI** → institutional memory means cost-per-outcome drops over time.

## 7. Hackathon Value

- **Instant "new category" legibility** — judges see something they've never seen: a company operating live.
- **Demo-dense** — debate, voting, memory recall, and human intervention all visible in one flow.
- **Technically credible** — custom kernel, event sourcing, real-time streaming signal depth, not a wrapper.

## 8. Future Startup Value

- **Category creation:** "Organization-as-Software."
- **Data moat:** lived organizational memory is non-cloneable.
- **Network effects:** DNA + org-template marketplace.
- **Expansion:** every department is a future vertical product.

## 9. Unique Differentiation

1. **Persistent organization** as the primitive (vs. ephemeral crews).
2. **Org DNA** — heritable, mutable governance & personality.
3. **Deliberation as a primitive** — structured debate + weighted voting + conflict resolution.
4. **Institutional memory + knowledge graph** — compounding, queryable.
5. **Real-time legibility** — the org is *watchable*, not a black box.
6. **Custom kernel** — actor + blackboard + event sourcing, purpose-built (see `ORCHESTRATOR.md`).

## 10. Competitive Analysis

| Competitor | What they are | Where BACHU wins |
|---|---|---|
| **CrewAI** | Python lib for role-based agent crews | No persistence, no DNA, no governance UI, no memory compounding, no real-time org view |
| **AutoGen (Microsoft)** | Conversational multi-agent framework | Research-grade primitive; not an org product; no institutional memory or governance surface |
| **LangGraph** | Stateful agent graph orchestration | Powerful graphs, but *developer plumbing*, not an organization product; no DNA/memory/evolution model |
| **Devin / vertical agents** | Single autonomous specialist | One role; BACHU is the multi-department org around it |
| **Lindy / Relevance "AI teams"** | Workflow + light multi-agent | Workflow-centric; lacks debate, DNA evolution, deep memory, and event-sourced auditability |
| **Notion/Slack AI** | Embedded copilots | Assistive, not autonomous orgs |

**Positioning statement:** *BACHU is to multi-agent frameworks what a company is to a group chat.*

## 11. Success Metrics

### Hackathon
- ⭐ Judges describe it as "a new category" (qualitative).
- ✅ Live mission completes with a *visible* debate, vote, memory recall, and human checkpoint in < 5 min.
- ✅ Zero hard crashes in the demo path; graceful degradation if a model call fails.

### Product (V1 leading indicators)
- **Activation:** % of new users who run ≥2 missions on the same org within 7 days (target ≥40%).
- **Compounding proof:** mission N quality score > mission 1 (human-rated, target +20% by mission 5).
- **Intervention trust:** % missions where user *chooses not* to override at checkpoints (rising = trust).
- **Retention:** orgs with ≥1 mission/week at week 4 (target ≥25%).
- **Cost curve:** $/successful-outcome trending down per org over time.

### Business (later)
- Paid orgs, seats, marketplace GMV, net revenue retention.

## 12. Failure Risks & Mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| **"Just a fancy chat"** perception | High | Lead with org chart + debate + memory recall; never open in a chat box |
| **Latency** (deliberation is many model calls) | High | Tiered models (Haiku routing, Sonnet workers, Opus for high-stakes), parallel departments, streaming-first UX (see `AI_ENGINE.md`) |
| **Cost** per mission | High | Model tiering, caching, deliberation budget caps, early-stop on consensus |
| **Theatrical-but-useless debate** | High | Debate must change outcomes (measured); critic gates ensure substance over performance |
| **Hallucinated "memory"** | Med | Memory is grounded in event log + KG with provenance; retrieval shows sources |
| **Demo fragility** | High | Deterministic demo seed + recorded fallback + health checks (see `DEMO.md`) |
| **Scope explosion** (23 docs ≠ 23 services) | Med | Modular monolith first; extract services only at scale (see `ARCHITECTURE.md`) |
| **Governance gaps** scaring enterprise | Med | RBAC + audit + checkpoints designed in from V1 |

## 13. Open Questions (tracked in `DECISIONS.md`)

- Pricing unit: per-org, per-seat, per-mission, or per-outcome?
- Do orgs run continuously (always-on) or per-mission (invoked)? (MVP: invoked; vision: optional always-on.)
- How aggressive should DNA mutation be by default? (Bias conservative; user-tunable.)
