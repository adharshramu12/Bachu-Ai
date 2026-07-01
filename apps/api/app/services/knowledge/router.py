"""Knowledge Router — gives each executive role only the sources appropriate
to its domain, instead of one generic brief shared by everyone.

``ROLE_SOURCES`` is the access-control list per spec section 6. Every adapter
call is independently best-effort (see ``adapters.py``); a role's research
never blocks or fails a mission, it just comes back thinner.
"""

from __future__ import annotations

import asyncio

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.services.knowledge.adapters import (
    UA,
    Finding,
    ResearchBrief,
    Source,
    search_arxiv,
    search_github,
    search_hackernews,
    search_web,
    search_wikipedia,
)

logger = get_logger("knowledge.router")

# Role-specific briefs are additive to the shared CEO-level overview brief —
# kept tighter than the overview's cap so the combined prompt stays bounded.
_MAX_BRIEF_CHARS = 4000

ROLE_SOURCES: dict[str, tuple[str, ...]] = {
    "research": ("web", "wikipedia", "arxiv", "github", "hackernews"),
    "cto": ("web", "github"),
    "marketing": ("web", "hackernews"),
    "finance": ("web",),
    "legal": ("web",),
}


async def _http_sourced(kinds: tuple[str, ...], query: str) -> list[Finding]:
    s = get_settings()
    calls = []
    async with httpx.AsyncClient(
        timeout=s.web_research_fetch_timeout_seconds,
        headers={"User-Agent": UA},
        follow_redirects=True,
    ) as client:
        if "wikipedia" in kinds:
            calls.append(search_wikipedia(client, query))
        if "arxiv" in kinds and s.knowledge_arxiv_enabled:
            calls.append(search_arxiv(client, query, s.knowledge_arxiv_max_results))
        if "github" in kinds and s.knowledge_github_enabled:
            calls.append(search_github(client, query, s.knowledge_github_max_results))
        if "hackernews" in kinds and s.knowledge_hackernews_enabled:
            calls.append(search_hackernews(client, query, s.knowledge_hackernews_max_results))
        if not calls:
            return []
        groups = await asyncio.gather(*calls)
    return [f for group in groups for f in group]


async def gather_for_role(role: str, query: str) -> ResearchBrief | None:
    """Role-specific, source-restricted research brief. None if disabled/empty."""
    s = get_settings()
    kinds = ROLE_SOURCES.get(role, ())
    if not kinds:
        return None

    tasks = []
    if "web" in kinds and s.web_research_enabled:
        tasks.append(search_web(query, s.web_research_max_results, s.web_research_timeout_seconds))
    tasks.append(_http_sourced(kinds, query))

    groups = await asyncio.gather(*tasks)
    findings: list[Finding] = [f for group in groups for f in group]
    if not findings:
        return None

    seen: set[str] = set()
    unique_sources: list[Source] = []
    lines: list[str] = []
    for f in findings:
        if f.source.url in seen:
            continue
        seen.add(f.source.url)
        unique_sources.append(f.source)
        lines.append(f"- {f.text}")

    brief = "\n".join(lines)[:_MAX_BRIEF_CHARS]
    logger.info("role_research_done", role=role, query=query[:80], sources=len(unique_sources))
    return ResearchBrief(query=query, brief=brief, sources=unique_sources)
