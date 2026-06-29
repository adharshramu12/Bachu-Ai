# BACHU — UI / UX Design

**Scope:** The visual and interaction design system that makes an organization feel *alive* and *legible*. Journeys are in `USER_FLOW.md`; this doc defines the look, the screens, the motion language, and the design rationale.

---

## 1. Design Thesis

> The interface should feel like a **mission-control room for a living company** — calm, dense, and alive. Not a chat app. Not a dashboard of charts. A place where you *watch an organization think.*

Three sensations to engineer for:
1. **Aliveness** — the org visibly thinks, talks, and decides (motion + streaming).
2. **Legibility** — you always understand *who* is doing *what* and *why* (provenance everywhere).
3. **Authority** — you feel like an executive in command, not a user poking a bot (governance UX).

## 2. Design Language

- **Aesthetic:** dark, focused "control room" by default (light mode available). High signal-to-noise; generous negative space around dense live data.
- **Type:** a clean grotesque (e.g., Inter / Geist) for UI; a mono (e.g., JetBrains Mono) for agent reasoning and artifacts — the mono subtly says "this is a thinking machine."
- **Color:** neutral base; each **department** gets a signature accent (Engineering = electric blue, Research = violet, Growth = green, Finance = amber, Legal = slate, Design = pink). Accents make the org chart and message particles instantly readable.
- **Status colors** are *labeled too* (never color-only): idle / thinking / debating / blocked / done.
- **Components:** shadcn/ui + Radix for accessible primitives; Tailwind for system consistency.

## 3. The Signature Screen — Live Mission View

A three-zone "cockpit":

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  TOP BAR: mission goal · state pill (EXECUTING) · cost $2.10/$5 · time 01:12   │
├───────────────┬───────────────────────────────────────────┬───────────────────┤
│  LEFT          │   CENTER — LIVING ORG CHART (the hero)     │  RIGHT             │
│  Departments   │                                            │  Live Channels /   │
│  & roster      │     ● CEO                                   │  Decision Log /    │
│  (who's active)│    ╱   ╲                                    │  Artifacts         │
│                │  ●Research  ●Engineering ●Growth            │  (tabbed)          │
│  click a role  │   pulsing   pulsing       idle             │                    │
│  → its stream  │   ▴ message particles flow between nodes    │  streams of agent  │
│                │                                            │  reasoning + votes │
├───────────────┴───────────────────────────────────────────┴───────────────────┤
│  BOTTOM: mission timeline scrubber (replayable) · checkpoint banner when paused │
└──────────────────────────────────────────────────────────────────────────────┘
```

- **Living Org Chart (React Flow + Framer Motion):** nodes are departments/roles. They **pulse when thinking**, **glow when debating**, **dim when idle**. **Message particles** animate along edges when agents communicate. New departments **spawn in** when the org wakes them. This is the "holy sh*t" visual.
- **Live Channels (right):** Slack-like streams per department; agent reasoning **streams token-by-token** (mono font, subtle caret). Typed messages render by intent (a `critique` looks different from a `report`).
- **Decision Log tab:** every debate as a card — question, positions, vote tally bars, the decision, and **dissent** (we proudly show disagreement).
- **Artifacts tab:** deliverables forming live (a doc filling in, a plan assembling).
- **Timeline scrubber:** drag to replay the mission like a recording (powered by the event log — `WEBSOCKET.md` §6).

## 4. The Debate Panel (the emotional peak)

When deliberation opens, a focused panel takes center stage:

```
┌─ DELIBERATION: "Which datastore for the API product?" ─ policy: weighted_expertise ─┐
│  ◐ Staff Engineer  — proposes Postgres        confidence 0.82   [rationale ▸]        │
│  ◑ Principal Arch. — proposes DynamoDB         confidence 0.71   [rationale ▸]        │
│  ⚑ Critic          — steelmans both, flags scaling risk on Postgres                  │
│  ── critique round 1 ─────────────────────────── revise ──────────────────────────  │
│  VOTE:  Postgres ▓▓▓▓▓▓░ 0.78   DynamoDB ▓▓░░ 0.22        DECISION ▸ Postgres        │
│  Dissent recorded: Principal Architect (scaling concern → mitigation noted)          │
└──────────────────────────────────────────────────────────────────────────────────┘
```

- Positions stream in; critiques thread; the **vote bar animates**; the decision lands with a satisfying state change. Dissent is *kept and shown* — this is what makes it feel like a real org, not a hive mind.

## 5. Governance UX (executive authority)

- **Checkpoint banner:** slides in calmly at the bottom — context + `Approve / Redirect / Edit / Veto`, with "see the debate" inline. Feels like signing off, not debugging.
- **Interject anywhere:** a composer at the bottom of any department channel — drop a directive; watch a "★ from you" message land and influence the next turns.
- **Veto:** a deliberate, slightly heavier control (confirm) — power that feels weighty.
- **Cost/budget meter** is always visible — transparency as a trust and control feature.

## 6. The Knowledge Map Screen

```
Interactive graph (nodes = decisions/facts/entities/artifacts; edges = relationships)
 • Filter by type / department / mission
 • Click a node → side panel with provenance, sources, and connected nodes
 • Watch nodes appear LIVE during a mission ("the org is learning")
 • Search → vector+graph hybrid highlights a subgraph
```
This makes "organizations remember" **explorable**, not abstract.

## 7. The DNA / Culture Screen

- **Trait dials** (risk, rigor, speed, autonomy, transparency, frugality…) rendered as a readable "personality fingerprint" (radar + sliders).
- **Values** as first-class cards.
- **Changelog:** a timeline of DNA evolution — *what changed, when, why, and which outcome drove it* — with one-click rollback. The org's "personality history."

## 8. Portfolio / Home

- Grid of **living org cards**: each shows status, last mission, memory size ("knows 142 facts"), and a DNA-personality glyph. Hover = a heartbeat animation (the org is alive even at rest). Actions: open, fork, compare, archive.

## 9. Motion Language

| Motion | Meaning |
|---|---|
| Soft node **pulse** | thinking / active |
| **Glow** ring | in a debate |
| Edge **particles** | inter-agent message in flight |
| Token **stream** + caret | agent reasoning live |
| Node **spawn** (scale-in) | department/role activated |
| Vote bar **fill** | tally updating |
| Artifact **assemble** | deliverable forming |

**Rules:** motion is *meaningful* (it encodes state), never decorative; everything respects `prefers-reduced-motion` (see §11); animations are GPU-cheap (transform/opacity only) to stay smooth under load.

## 10. Frontend Architecture (UX-relevant)

- **Next.js + React**, the Live Mission View as a **client island** subscribed to WS.
- **Zustand** store fed by a **client-side event reducer** — the same event-sourcing mental model as the server; the UI is literally a projection of the event stream, so resume/replay are natural.
- **React Flow** for the org graph; **Framer Motion** for state transitions; **TanStack Query** for read-model fetches; **virtualized** channel lists for performance under high message volume.
- **Optimistic + reconciled:** interventions render instantly, reconcile when the event returns.

## 11. Accessibility (non-negotiable)

- **WCAG 2.1 AA** target. All info conveyed by motion/color also has **text/ARIA status** (e.g., a node announces "Engineering — debating").
- **`prefers-reduced-motion`:** full functionality with particles/pulses replaced by static status indicators.
- **Keyboard-navigable** org chart, channels, and governance controls; visible focus rings.
- **Screen-reader narration** of mission state changes via an ARIA live region (the org's activity is *audible*, not just visual).
- **Contrast** ≥ 4.5:1; color-blind-safe department palette with shapes/labels as secondary encoding.

## 12. Performance Budgets (perceived quality)

- First meaningful paint of the org view < 1.5s; first streamed token < 2s.
- 60fps on the org chart with ≤ ~50 nodes; degrade particle density gracefully beyond.
- Channel virtualization keeps memory flat during long missions.

## 13. Design Rationale & Trade-offs

- **Org chart as the hero (not chat):** the single most important choice — it *is* the category signal. **Trade-off:** harder to build than a chat list. **Worth it** — it's the demo and the differentiation.
- **Mono font for reasoning:** subtly frames agents as thinking systems; cheap signal, big effect.
- **Showing dissent + cost:** counterintuitively, exposing disagreement and spend *builds* trust — legibility beats polish-by-hiding.
- **Motion-as-meaning:** risks feeling busy. **Mitigated** by strict "motion encodes state" discipline + reduced-motion parity.
