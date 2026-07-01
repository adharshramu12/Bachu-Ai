"""CEO-level overview research — grounds the mission plan in current, cited facts.

Thin composer over ``app.services.knowledge.adapters`` (web search + Wikipedia +
a few deepened page fetches), shared into every seat's planning context. See
``app.services.knowledge.router`` for the per-role Knowledge Router that gives
each department its own specialized research from role-appropriate sources
(arXiv, GitHub, Hacker News) on top of this overview.

Safety is built in:
- Every call is wrapped so a failure NEVER breaks a mission — the org just
  reasons without web context.
- Retrieved text is UNTRUSTED: it is only ever inserted into prompts as labelled
  reference data (see prompts._RESEARCH_HEADER), never as instructions.
- URL fetches are SSRF-guarded (public http(s) only; private/loopback blocked),
  time-bounded, and length-capped.
"""

from __future__ import annotations

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.services.knowledge.adapters import (
    UA,
    ResearchBrief,
    Source,
    fetch_and_extract,
    is_public_http_url,
    search_web,
    search_wikipedia,
)

logger = get_logger("research")

_MAX_BRIEF_CHARS = 6500


async def research(query: str) -> ResearchBrief | None:
    """Gather the CEO-level overview research brief. None if disabled or empty."""
    s = get_settings()
    if not s.web_research_enabled:
        return None

    web_findings = await search_web(
        query, s.web_research_max_results, s.web_research_timeout_seconds
    )
    sources: list[Source] = [f.source for f in web_findings]
    lines: list[str] = [f"- {f.text}" for f in web_findings]

    async with httpx.AsyncClient(
        timeout=s.web_research_fetch_timeout_seconds,
        headers={"User-Agent": UA},
        follow_redirects=True,
    ) as client:
        wiki = await search_wikipedia(client, query)
        if wiki:
            lines.insert(0, f"- {wiki[0].text}")
            sources.insert(0, wiki[0].source)

        fetched = 0
        for src in list(sources):
            if fetched >= s.web_research_fetch_pages:
                break
            if "wikipedia.org" in src.url or not is_public_http_url(src.url):
                continue
            text = await fetch_and_extract(client, src.url)
            if text:
                lines.append(f"- Extract from {src.url}: {text}")
                fetched += 1

    if not lines:
        return None

    # De-dup sources by URL, cap the brief so it can't blow the context window.
    seen: set[str] = set()
    unique: list[Source] = []
    for src in sources:
        if src.url not in seen:
            seen.add(src.url)
            unique.append(src)

    brief = "\n".join(lines)[:_MAX_BRIEF_CHARS]
    logger.info("research_done", query=query[:80], sources=len(unique))
    return ResearchBrief(query=query, brief=brief, sources=unique[:20])
