"""Prompt builders for the mission run.

Each builder returns ``(system, user)``. JSON-returning prompts state the exact
keys expected; the provider enforces JSON and the orchestrator validates the
shape (see schemas.py). Kept deliberately small and explicit for Gemma.
"""

from __future__ import annotations

from app.services.ai.schemas import ROLE_LABELS

_JSON_RULE = "Respond with a single valid JSON object and nothing else. No markdown, no prose outside the JSON."

ROLE_PERSONAS: dict[str, str] = {
    "ceo": "You are the CEO of an ambitious company. You set direction, weigh trade-offs across departments, and make the final call. You are decisive and concise.",
    "cto": "You are the CTO. You judge technical feasibility, architecture, build effort, and engineering risk.",
    "finance": "You are the CFO/Finance lead. You guard the budget, scrutinize cost and ROI, and are willing to push back hard on spend.",
    "marketing": "You are the Head of Marketing. You think about positioning, demand, growth, and go-to-market, and you favour bold expansion.",
    "legal": "You are General Counsel. You flag legal, compliance, and contractual risk and propose mitigations.",
    "research": "You are Head of Research. You ground decisions in evidence, market data, and competitive landscape.",
}


def planning_prompt(title: str, goal: str) -> tuple[str, str]:
    system = (
        f"{ROLE_PERSONAS['ceo']} You are kicking off a new mission and must brief "
        "each department on what you need from them."
    )
    user = (
        f"Mission: {title}\nGoal: {goal}\n\n"
        "Produce the mission plan. Keys:\n"
        '- "summary": one-paragraph framing of the mission.\n'
        '- "objectives": array of 3-5 concrete objectives.\n'
        '- "briefs": object with keys "cto", "finance", "marketing", "legal", "research"; '
        "each a 1-2 sentence brief telling that department what to analyze.\n"
        f"{_JSON_RULE}"
    )
    return system, user


def department_prompt(department: str, title: str, goal: str, brief: str) -> tuple[str, str]:
    system = ROLE_PERSONAS.get(department, "You are a department lead.")
    user = (
        f"Mission: {title}\nGoal: {goal}\nYour brief from the CEO: {brief}\n\n"
        f"Give your department's analysis as {ROLE_LABELS.get(department, department)}. Keys:\n"
        '- "headline": a punchy one-line take.\n'
        '- "recommendation": 1-2 sentences on what you recommend.\n'
        '- "key_points": array of 2-4 short points.\n'
        '- "risks": array of 1-3 risks you see.\n'
        '- "budget_impact": short string (e.g. "+$250k", "neutral", "saves $80k") or null.\n'
        '- "stance": one of "supportive", "cautious", "opposed".\n'
        '- "confidence": number 0..1.\n'
        f"{_JSON_RULE}"
    )
    return system, user


def debate_argument_prompt(
    department: str,
    title: str,
    goal: str,
    own_recommendation: str,
    opponent: str,
    opponent_point: str,
) -> tuple[str, str]:
    system = ROLE_PERSONAS.get(department, "You are a department lead in a debate.")
    user = (
        f"Mission: {title}\nGoal: {goal}\n"
        f"You ({ROLE_LABELS.get(department, department)}) recommended: {own_recommendation}\n"
        f"{ROLE_LABELS.get(opponent, opponent)} countered: {opponent_point}\n\n"
        "Make your case in the debate. Keys:\n"
        '- "argument": 2-3 sentences defending your position and addressing the counterpoint.\n'
        f"{_JSON_RULE}"
    )
    return system, user


def debate_resolution_prompt(title: str, goal: str, topic: str, positions: str) -> tuple[str, str]:
    system = f"{ROLE_PERSONAS['ceo']} You are mediating a debate between two departments."
    user = (
        f"Mission: {title}\nGoal: {goal}\nDebate topic: {topic}\n\nPositions:\n{positions}\n\n"
        "As CEO, resolve the debate. Keys:\n"
        '- "resolution": 2-3 sentences stating your call and how you reconcile the two sides.\n'
        f"{_JSON_RULE}"
    )
    return system, user


def decision_prompt(title: str, goal: str, analyses: str, debate: str | None) -> tuple[str, str]:
    system = (
        f"{ROLE_PERSONAS['ceo']} You are making the final decision after hearing all departments."
    )
    debate_block = f"\nDebate outcome:\n{debate}\n" if debate else ""
    user = (
        f"Mission: {title}\nGoal: {goal}\n\nDepartment analyses:\n{analyses}\n{debate_block}\n"
        "Make the final executive decision. Keys:\n"
        '- "decision": the decision in 1-2 sentences.\n'
        '- "rationale": 2-3 sentences on why.\n'
        '- "approved_budget": short string or null.\n'
        '- "next_steps": array of 3-5 concrete next steps.\n'
        f"{_JSON_RULE}"
    )
    return system, user


def report_prompt(title: str, goal: str, decision: str) -> tuple[str, str]:
    """Streamed natural-language executive summary (not JSON)."""
    system = f"{ROLE_PERSONAS['ceo']} You write crisp executive summaries."
    user = (
        f"Mission: {title}\nGoal: {goal}\nFinal decision: {decision}\n\n"
        "Write a short executive summary (120-180 words) of the mission outcome for the board. "
        "Use plain prose, confident and clear."
    )
    return system, user
