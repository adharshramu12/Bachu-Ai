# BACHU — User Flow

**Scope:** The end-to-end journeys a user takes, the states they pass through, and the principles that make those journeys feel like *running an organization* rather than *prompting a model*. Visual/interaction detail in `UI_UX.md`.

---

## 1. Flow Principles

1. **Never open in a chat box.** The first surface is the **org**, not a text prompt. This single choice signals "new category."
2. **Found → Mission → Witness → Govern → Remember.** Every journey maps to a product pillar (`PRD.md` §4).
3. **The user is the executive,** not the operator. They set direction and make the calls only an executive should; the org handles the rest.
4. **Always show "why."** Every decision is one click from its rationale.

## 2. Top-Level Journeys

```
A. First-Run / Found an Organization
B. Run a Mission (the core loop)
C. Govern (checkpoints & intervention)
D. Witness Memory & Evolution (the compounding payoff)
E. Manage the Org Portfolio
```

## 3. Journey A — Found an Organization

```
Landing ─► "Found your organization"
   │
   ├─ Choose a starting genome (DNA template): Lean Startup · Enterprise Rigor · Research Lab · Studio · Ops Machine · From scratch
   │       (each shows its personality: risk, rigor, decision style, sample behavior)
   ├─ Name it; pick a domain/purpose (one line)
   ├─ Suggested departments appear (editable): Research, Engineering, Growth… (toggle on/off)
   ├─ Preview the org chart assembling (animated) ─► "Hire" / Confirm
   └─► Org dashboard: an empty, idle company waiting for its first mission
```

- **Time-to-org: < 60 seconds.** The wow is watching a company *materialize*, not filling a form.
- **Default-good:** templates mean a novice gets a credible org instantly; an expert can edit every role.

## 4. Journey B — Run a Mission (the core loop)

```
Org dashboard ─► "Give your organization a mission"
   │  (single goal box + optional constraints, success criteria, budget)
   ▼
SCOPING     Conductor reads the goal; org chart highlights which departments will engage (live)
   ▼
PLANNING    A plan/DAG forms on screen; tasks slot into departments (you can peek at the plan)
   ▼
EXECUTING   Departments "wake up": nodes pulse, message particles fly between teams,
            agents stream their thinking into live channels, artifacts begin forming
   ▼
DELIBERATING (when it happens) A debate panel opens: positions, critiques, a vote, a decision
            ── this is the signature moment: you watch the org *argue and decide*
   ▼
CHECKPOINT  (if a gate is hit) Mission pauses; you get context + options (approve/redirect/edit/veto)
   ▼
SYNTHESIS   Outputs consolidate into the deliverable; a Critic does a visible QA pass
   ▼
DELIVERED   Final artifact appears; cost + time shown; "what the org learned" summary
   ▼
EVOLVING    (background) memory written, knowledge map grows, DNA may propose a tweak (you're notified)
```

**The felt experience:** like watching a high-performing startup's Slack + Linear + boardroom, sped up — legible, alive, accountable. (`VISION.md` §3.)

## 5. Journey C — Govern (checkpoints & intervention)

Two modes, both first-class (not error paths):

**Synchronous gate (checkpoint):**
```
Mission pauses ─► modal/inline card:
   "Engineering wants to commit to a Postgres-based architecture. Approve?"
   • See the debate that led here (one click)   • Approve   • Redirect (edit constraints)   • Veto
```

**Asynchronous interjection (any time):**
```
User drops a note into any department's live channel:
   "Bias toward speed — we ship Friday."
   ─► the targeted agents incorporate it on their next turn (you see it land)
```

- **Veto** hard-stops a task/decision; the org gracefully unwinds and re-routes.
- Every intervention is recorded and **teaches the org** the user's preferences over time (feeds DNA + memory).

## 6. Journey D — Witness Memory & Evolution (the payoff)

```
Run a *second*, related mission on the same org:
   ▼
SCOPING shows recall: "Recalling 2 prior decisions + 1 playbook from Mission #1" (with sources)
   ▼
Planning is faster; the org doesn't relitigate settled questions; quality is visibly higher
   ▼
Knowledge Map screen: explore nodes/edges; click a decision → its rationale, dissent, dependencies
   ▼
DNA Changelog: see how the org's personality shifted ("rigor 0.6→0.65 after review bounced twice")
```

This is the journey that proves **"organizations remember and evolve"** — and it's the strongest argument that this is an institution, not a crew. (Demo-critical — see `DEMO.md`.)

## 7. Journey E — Manage the Org Portfolio

```
Home ─► grid of your organizations (each a living card: status, last mission, memory size, DNA personality)
   • Open an org ─► its dashboard + mission history
   • Fork an org (clone genome ± memory) for A/B or a "subsidiary"
   • Compare two orgs' DNA / outcomes
   • Archive / export an org
```

## 8. State Map (what the user can be looking at)

```
[Portfolio] ─► [Org Dashboard] ─► [Live Mission View] ──► [Decision Detail]
                     │                    │            └─► [Checkpoint/Intervention]
                     │                    └─► [Artifact View]
                     ├─► [Knowledge Map]
                     ├─► [DNA / Culture]  (+ changelog)
                     └─► [Departments & Roles]  (org design)
```

## 9. Empty, Loading & Error States (felt-quality details)

- **Empty org:** "idle company" — desks quiet, waiting for a mission (inviting, not blank).
- **Scoping/planning:** the org chart *thinks* (subtle pulse) before work begins — no dead spinners.
- **Model hiccup:** an agent shows "reconsidering…" and retries; the mission never just freezes.
- **Realtime drop:** a quiet "reconnecting — your org is still working" banner; on reconnect, the timeline backfills (it was never lost — `WEBSOCKET.md` §6).
- **Budget pause:** a calm executive decision — "We've spent $4.00 of $4.00. Continue?" — not an error.

## 10. Accessibility & Inclusivity

- The "alive" animation is **augmentation, not the only signal** — every live state has a text/status equivalent (screen-reader friendly).
- Motion-reduced mode preserves all information without particle effects.
- Color is never the sole carrier of meaning (status also labeled). Full detail in `UI_UX.md` §Accessibility.

## 11. Why These Flows Win

- **Org-first entry** kills the "it's just a chatbot" reflex immediately.
- **Witnessing the debate** is the emotional peak that makes BACHU unforgettable in a demo and trustworthy in production.
- **Second-mission recall** is the rational peak that proves compounding value.
- **Governance as a first-class flow** is what makes an enterprise comfortable handing a function to software.
