# BACHU — Agents (Roles & Departments)

**Scope:** What an "agent" is in BACHU, how roles and departments are defined, instantiated, and governed. Agents are *leaves of an organization*, not free-floating bots. See `ORCHESTRATOR.md` for how they're scheduled and `ORGANIZATION_DNA.md` for the values they inherit.

---

## 1. Vocabulary

- **Role** — a persistent persona definition (title, expertise, voice, tools, model tier). The "job description."
- **Agent (Role instance)** — a Role activated within a mission as a Role *actor* with a mailbox and context.
- **Department** — a functional unit grouping roles under a charter (e.g., Engineering, Research, Growth, Finance, Legal, Design, Ops).
- **Org** — the persistent aggregate that owns departments, roles, DNA, memory, and knowledge.

> Crucially, a Role is **not** a prompt. It's a typed, persistent entity with memory access, tool permissions, and a place in the org's governance.

## 2. Role Definition (schema)

```jsonc
{
  "role_id": "uuid",
  "org_id": "uuid",
  "department_id": "uuid",
  "title": "Staff Software Engineer",
  "archetype": "ic | lead | chair | critic | liaison",
  "expertise": ["distributed-systems", "api-design"],   // drives voting weight + recall relevance
  "voice": "precise, terse, evidence-driven",            // persona/communication style
  "seniority": 0.0-1.0,                                   // influences chair/tiebreak + voting weight
  "model_tier": "auto | router | worker | reasoner",     // overridable by DNA/risk
  "tools": ["web.search", "code.exec"],                  // least-privilege allowlist
  "checkpoint_classes": ["external_comms"],              // actions that force human gates for this role
  "system_seed": "…",                                    // role identity layer of the prompt
  "kpis": ["correctness", "latency"],                    // what "good" means for this role
  "created_from": "template:eng.staff-engineer@1.2"      // provenance/versioning
}
```

## 3. Department Definition (schema)

```jsonc
{
  "department_id": "uuid",
  "org_id": "uuid",
  "name": "Engineering",
  "charter": "Own technical feasibility, design, and implementation quality.",
  "chair_role_id": "uuid",                 // who breaks ties / leads deliberation here
  "roster": ["role_id", "..."],
  "spawn_policy": "always | on_demand",    // on_demand depts wake only when a task needs them
  "decision_scope": ["architecture", "tech-feasibility"],
  "interfaces": ["depends_on:Research", "delivers_to:Synthesis"]
}
```

## 4. Default Org Blueprint (starter departments)

A net-new org or a DNA template can ship with a sensible default set; the Conductor spawns only what a mission needs:

| Department | Charter (short) | Example roles |
|---|---|---|
| **Office of the CEO** | Set direction, break ties, own outcomes | CEO (chair), Chief of Staff (liaison) |
| **Research** | Gather/verify facts, scan landscape | Lead Researcher, Analyst, Fact-Checker (critic) |
| **Engineering** | Technical feasibility & build quality | Principal Architect (chair), Staff Engineer, QA (critic) |
| **Product** | Define what to build & why | PM (chair), Product Designer |
| **Growth/Marketing** | Reach & messaging | Growth Lead, Copywriter, Channel Strategist |
| **Finance** | Cost, ROI, budget discipline | CFO (chair), FP&A Analyst |
| **Legal/Compliance** | Risk & policy (on_demand) | General Counsel (chair) |
| **Operations** | Execution, logistics, delivery | Ops Lead, Coordinator |

These are **data**, not code — fully editable per org. The point is a credible, legible org, not a fixed taxonomy.

## 5. Agent Lifecycle (within a mission)

```
INSTANTIATED  (Role → Agent actor; mailbox created)
   ▼
HYDRATED      (prompt assembled: identity + DNA + charter + memory recall + task + blackboard)
   ▼
ACTIVE        (executes turns: reason → maybe tool-call → emit structured BMP message)
   ▼
DELIBERATING  (participates in debate/vote when invoked)
   ▼
REPORTING     (writes results/artifacts to blackboard)
   ▼
DORMANT       (no current task; retained for the mission)
   ▼
RELEASED      (mission ends; episodic traces captured for memory)
```

## 6. Anatomy of a Turn

1. **Receive** a BMP message (task assignment, question, critique request, vote request).
2. **Recall** — fetch relevant memory bundle (kernel provides; role can request more within budget).
3. **Reason** — model call (tier per role/risk), streamed.
4. **Act** — optional tool calls (sandboxed, allowlisted), each an event.
5. **Produce** — a **structured BMP output** (intent + payload) plus a `display` string for humans.
6. **Emit** — events to the bus (message, artifact, tool result, optional `escalate`/`disagree`).

Every step is observable and budgeted. The Critic archetype can intercept outputs for a quality gate before they propagate.

## 7. Special Archetypes

- **Chair** — leads deliberation in its department; holds tiebreak per DNA; synthesizes department position.
- **Critic** — red-teams/steelmans proposals, runs QA gates, scores debate substance (anti-theater). Cheap-tier pre-pass, escalates real issues.
- **Liaison (HumanLiaison / Chief of Staff)** — proxies human interventions into the org graph and surfaces checkpoints/digests to the user.
- **CEO** — top-level chair; owns final tiebreak and mission outcome; only engaged for cross-department conflicts or high-stakes calls (cost discipline).

## 8. Governance Inherited from DNA

Each agent inherits, from Org DNA:
- **Risk tolerance** → how boldly it proposes, when it escalates.
- **Decision style** → consensus vs. chair-decides vs. democratic (affects how it argues/votes).
- **Communication norms** → terseness, formality, how much it shows reasoning.
- **Rigor** → how many critique rounds, how strict the Critic gate.

This is why two orgs with identical rosters behave differently: the DNA changes how the *same* roles think and interact. (See `ORGANIZATION_DNA.md`.)

## 9. Memory & the Agent

- Agents **read** scoped memory (org + department + task relevance) — never the whole org dump.
- Agents **propose** memory writes (findings, decisions) but don't write durable memory directly; the Reflection step curates writes to prevent memory pollution. (See `MEMORY_ENGINE.md` §Write path.)
- Agents accrue a lightweight **per-role reputation** (historical KPI performance) that can feed voting weight and staffing — an org learns *which roles are reliable for what*.

## 10. Tools & Permissions

- Tools are allowlisted per role (least privilege). A Researcher gets `web.search`; an Engineer gets `code.exec`; a Copywriter gets neither shell nor send-email without a gate.
- Risky tool classes (`external_comms`, `spend`, `data.delete`) are **checkpoint classes** → human gate regardless of role. (Security model in `SECURITY.md`.)

## 11. Extensibility

- **Author a role/department** via templates (versioned, shareable) — no kernel change.
- **Role marketplace** (future): import a battle-tested "Staff Security Engineer@2.1" into your org.
- **Composable orgs:** DNA template + department set + role roster = a reusable, forkable organization blueprint (the unit the marketplace sells — `ROADMAP.md`).

## 12. Anti-Patterns We Reject

- ❌ **Roles as throwaway prompts** — ours are persistent, governed entities with memory and permissions.
- ❌ **Flat agent swarms** — we model hierarchy and charters because legibility and accountability require it.
- ❌ **Unbounded chatter** — turns are typed, budgeted, and terminate in structured outputs.
- ❌ **One model to rule all roles** — tiering matches cost to stakes.
