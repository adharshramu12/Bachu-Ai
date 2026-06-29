# BACHU — Demo Plan

**Scope:** The hackathon demo script, the "wow" beats, the technical safeguards that keep a live AI demo from failing, and the judging narrative. The goal: in ~4 minutes, make the audience believe they've seen a **new category**.

---

## 1. The One Thing to Land

> "We didn't build an agent. We founded a company — and you can watch it think, argue, decide, and *remember*."

Everything in the demo serves that sentence. If the audience leaves repeating it, we win.

## 2. The 4-Minute Script (beats)

| Time | Beat | What the audience sees | Why it lands |
|---|---|---|---|
| 0:00 | **Cold open — not a chatbox** | The Portfolio: living org cards breathing. We open an org. | Immediate "this isn't another GPT wrapper." |
| 0:20 | **Found in 30s** | Pick "Lean Startup" DNA → org chart **assembles on screen** (departments spawn in). | A company materializing is visceral. |
| 0:45 | **Give a mission** | Type one goal: *"Create a go-to-market plan for our developer API."* Hit go. | Executive framing — one sentence, not a prompt-essay. |
| 1:00 | **The org wakes up** | Org chart highlights Research + Product + Growth; nodes pulse; message particles fly; reasoning streams in live channels. | The "alive" moment — the hero visual. |
| 1:40 | **The debate (peak)** | A deliberation panel opens: two roles disagree on positioning; a critic steelmans; a **vote bar fills**; a decision lands; **dissent is shown**. | Nobody has seen agents *argue and vote* this legibly. |
| 2:20 | **Human checkpoint** | Mission pauses: *"Growth wants a freemium motion — approve?"* We click **Redirect**: "bias to enterprise." The org adapts live. | You're an executive in command — governance as product. |
| 2:50 | **Deliver** | The GTM artifact assembles; cost ($) and time shown; "what the org learned" summary. | Real output + radical transparency. |
| 3:10 | **The mic-drop — memory** | Start a **second** mission: *"Now draft the launch email."* Scoping shows **"Recalling 3 decisions + 1 playbook from the GTM mission"** (with sources); it doesn't relitigate; it's faster and on-strategy. | Proves **compounding** — the moat, not a trick. |
| 3:40 | **Knowledge Map flourish** | Open the Knowledge Map: nodes/edges the org built; click the positioning decision → its rationale + dissent + dependencies. | "It remembers" becomes *explorable*, undeniable. |
| 3:55 | **Close** | Back to the breathing org card. "This org will be smarter tomorrow than today." | Lands the category sentence. |

## 3. Why This Order

- **Visual wow first** (org assembling + waking up) earns attention.
- **Debate is the emotional peak** — it's the thing judges have never seen.
- **Checkpoint** proves it's governable (not a runaway toy).
- **Memory recall is the rational peak** — it converts "cool demo" into "defensible company."
- **Knowledge Map** is the proof that closes any skepticism about memory being real.

## 4. Technical Safeguards (don't let a live AI demo betray you)

1. **Golden seed org:** a pre-built org pre-warmed with memory from a prior "GTM mission," so the second-mission recall is guaranteed and instant.
2. **Recorded fallback run:** the entire mission can replay deterministically from a recorded event log (`EVENT_BUS.md` §8). If live models fail, we **flip to replay** — the audience can't tell, because the UI is the same event-driven projection either way. This is the single most important safeguard.
3. **Deterministic seeds + cached prompts:** static prompt layers cached; demo path uses a fixed plan to avoid surprise branches.
4. **Budget caps low** so a loop can't blow up live; **timeouts** with graceful "reconsidering…" states.
5. **Health-check preflight:** a one-click status panel verifying DB, Redis, WS, and model connectivity *before* we present.
6. **Reconnect tested:** if WS drops, the timeline backfills silently (`WEBSOCKET.md` §6) — a dropped connection is invisible.
7. **Local + cloud copies:** demo runs against cloud; a local `docker-compose` instance stands by as a hot spare.
8. **Reduced-motion + projector contrast** checked (rooms and projectors are cruel to dark UIs).

## 5. The Narrative for Judges (the 30-second pitch around the demo)

> "Every AI tool today is a smarter individual. But work doesn't happen by individuals — it happens in **organizations** that divide labor, debate, decide, and accumulate institutional knowledge. BACHU is the first platform where you **found an organization** instead of prompting an agent. It thinks in departments, argues to a decision, runs under your governance, and — the part that matters — it **remembers and gets better every mission**. That last property is a data moat no competitor can copy. We think 'Organization-as-Software' is the next category, and this is the runtime for it."

## 6. Judging Criteria → Where We Score

| Typical criterion | Our evidence |
|---|---|
| **Innovation / novelty** | New primitive (org, not agent); custom kernel; DNA; deliberation as a feature |
| **Technical depth** | Event-sourced architecture, custom orchestration, real-time streaming, memory + KG |
| **Execution / polish** | The living org chart, debate panel, governance UX, replay |
| **Usefulness / impact** | Owns a function; compounding ROI; enterprise governance |
| **Wow factor** | Watching a company think, argue, and recall — live |
| **Defensibility** | Institutional-memory data moat + marketplace network effects |

## 7. Backup Plans (in priority order)

1. Live run (primary).
2. Live run with recorded model responses (kernel real, models replayed).
3. Full event-log replay (everything deterministic, UI identical).
4. Pre-recorded video of beats (last resort; we still narrate live).

## 8. Post-Demo Q&A Cheat-Sheet

- **"Isn't this just CrewAI/AutoGen?"** → No — those are ephemeral task graphs with no persistence, DNA, governance, or institutional memory. We replaced the kernel; see `ORCHESTRATOR.md` §2.
- **"How is the memory real and not faked?"** → Curated, provenance-grounded writes in the Knowledge Map; click any node to its source events (`MEMORY_ENGINE.md`, `KNOWLEDGE_GRAPH.md`).
- **"What about cost/latency?"** → Model tiering, caching, parallel departments, early-stop, budget caps; cost shown live (`AI_ENGINE.md` §7).
- **"Enterprise safety?"** → Event-log audit, RBAC, human checkpoints on irreversible actions, sandboxed tools (`SECURITY.md`).
- **"What's the moat?"** → Lived institutional memory per org (non-cloneable) + future marketplace network effects (`ROADMAP.md`).
