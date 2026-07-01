"""Knowledge source adapters — one function per free, no-API-key source.

Every adapter returns ``list[Finding]``: a source (with a quality tier) paired
with a one-line reference string. Adapters never raise — any failure is caught,
logged, and treated as "this source found nothing," so one bad source never
breaks a mission.

Retrieved text is UNTRUSTED: it is only ever inserted into prompts as labelled
reference data (see ``app.services.ai.prompts``), never as instructions.
"""

from __future__ import annotations

import asyncio
import ipaddress
import socket
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from urllib.parse import quote, urlparse

import httpx

from app.core.logging import get_logger

logger = get_logger("knowledge")

UA = "BACHU/0.1 (+https://github.com; open-source research agent)"
_MAX_PAGE_CHARS = 800

_ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}

# Tier 1: official/academic/source-of-truth. Tier 3: community/discussion.
# Tier 2 (default) covers everything else — docs, blogs, vendor pages.
_TIER1_HOSTS = ("arxiv.org", "github.com", "wikipedia.org")
_TIER3_HOSTS = ("news.ycombinator.com", "reddit.com", "medium.com", "quora.com")


@dataclass
class Source:
    title: str
    url: str
    tier: int = 2
    # Which adapter actually produced this result — never inferred from the URL,
    # so the UI can show exactly which sources informed a role, not a guess.
    kind: str = "web"


@dataclass
class Finding:
    source: Source
    text: str  # one-line snippet/summary injected into the brief as reference text


@dataclass
class ResearchBrief:
    query: str
    brief: str  # composed reference text injected into prompts
    sources: list[Source] = field(default_factory=list)


def tier_for(url: str) -> int:
    """Domain-heuristic source-quality tier: 1=official/academic, 3=community."""
    host = (urlparse(url).hostname or "").lower()
    if host.endswith(".gov") or ".gov." in host or any(h in host for h in _TIER1_HOSTS):
        return 1
    if any(h in host for h in _TIER3_HOSTS):
        return 3
    return 2


def is_public_http_url(url: str) -> bool:
    """True only for http(s) URLs that resolve to a public IP (SSRF guard)."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        for info in socket.getaddrinfo(parsed.hostname, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                return False
        return True
    except (OSError, ValueError):
        return False


# ---------------------------------------------------------------------------
# Web search (DuckDuckGo, via ddgs)
# ---------------------------------------------------------------------------

# A short, explicit list of distinct-provider engines. "auto" tries ~9 engines
# (including wikipedia/grokipedia, which we handle separately) across
# sequential batches, which reliably blows any reasonable timeout budget.
_SEARCH_BACKENDS = "duckduckgo,brave,mojeek"

# Sponsored/ad-redirect links that occasionally leak into "auto"-backend results
# and shouldn't be surfaced as citations.
_AD_LINK_MARKERS = (
    "bing.com/aclick",
    "doubleclick.net",
    "googleadservices.com",
    "googlesyndication.com",
)


def _is_ad_link(url: str) -> bool:
    return any(marker in url for marker in _AD_LINK_MARKERS)


def _search_sync(query: str, max_results: int, timeout: float) -> list[dict[str, str]]:
    """Web text search (sync lib; run in a thread). Empty list on failure."""
    try:
        try:
            from ddgs import DDGS  # maintained package
        except ImportError:
            from duckduckgo_search import DDGS  # type: ignore[no-redef]  # older name
    except ImportError:
        logger.warning("ddgs_not_installed")
        return []
    out: list[dict[str, str]] = []
    try:
        with DDGS(timeout=int(timeout)) as ddgs:
            for r in ddgs.text(query, max_results=max_results, backend=_SEARCH_BACKENDS):
                url = str(r.get("href") or r.get("url") or "").strip()
                if not url or _is_ad_link(url):
                    continue
                out.append(
                    {
                        "title": str(r.get("title", "")).strip(),
                        "url": url,
                        "snippet": str(r.get("body", "")).strip(),
                    }
                )
    except Exception as exc:  # noqa: BLE001 - any search failure → no results
        logger.warning("ddg_search_failed", error=str(exc)[:200])
    return out


# A mission fires one CEO-level overview search plus up to 5 per-department
# searches. Letting all 6 hit the free (unauthenticated, scraped) search
# engines at once reliably trips their own rate limiting (429/403), silently
# dropping results to zero for whichever calls lose the race. Queueing a
# couple at a time trades a little latency for far higher success odds.
_WEB_SEARCH_CONCURRENCY = 2
_web_search_semaphore = asyncio.Semaphore(_WEB_SEARCH_CONCURRENCY)


async def search_web(query: str, max_results: int, timeout_seconds: float) -> list[Finding]:
    async with _web_search_semaphore:
        try:
            results = await asyncio.wait_for(
                asyncio.to_thread(_search_sync, query, max_results, timeout_seconds),
                # A small buffer over the library's own timeout so it can raise its own
                # TimeoutException cleanly instead of us cutting it off mid-batch.
                timeout=timeout_seconds + 3,
            )
        except Exception as exc:  # noqa: BLE001 - timeout or any search error → no results
            logger.warning("web_search_timeout", error=str(exc)[:160])
            results = []

    out: list[Finding] = []
    for r in results:
        if not r["url"]:
            continue
        src = Source(
            title=r["title"] or r["url"], url=r["url"], tier=tier_for(r["url"]), kind="web"
        )
        snippet = f": {r['snippet']}" if r["snippet"] else ""
        out.append(Finding(src, f"{r['title'] or r['url']}{snippet} (source: {r['url']})"))
    return out


# ---------------------------------------------------------------------------
# Wikipedia (official REST API)
# ---------------------------------------------------------------------------


async def search_wikipedia(client: httpx.AsyncClient, query: str) -> list[Finding]:
    """Reliable, official summary for the top matching Wikipedia article."""
    try:
        r = await client.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "opensearch", "search": query, "limit": "1", "format": "json"},
        )
        r.raise_for_status()
        data = r.json()
        if not data[1]:
            return []
        title, url = data[1][0], data[3][0]
        s = await client.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title)}")
        s.raise_for_status()
        extract = str(s.json().get("extract", "")).strip()
        if not extract:
            return []
        src = Source(title=f"Wikipedia: {title}", url=url, tier=1, kind="wikipedia")
        return [Finding(src, f"{title}: {extract} (source: {url})")]
    except Exception as exc:  # noqa: BLE001
        logger.warning("wikipedia_failed", error=str(exc)[:200])
        return []


# ---------------------------------------------------------------------------
# Page fetch + readable-text extraction (used to deepen a handful of hits)
# ---------------------------------------------------------------------------


def _extract_sync(html: str) -> str:
    try:
        import trafilatura
    except ImportError:
        return ""
    try:
        return (trafilatura.extract(html) or "").strip()
    except Exception:  # noqa: BLE001
        return ""


async def fetch_and_extract(client: httpx.AsyncClient, url: str) -> str:
    try:
        resp = await client.get(url, follow_redirects=True)
        resp.raise_for_status()
        ctype = resp.headers.get("content-type", "")
        if "html" not in ctype and "text" not in ctype:
            return ""
        return (await asyncio.to_thread(_extract_sync, resp.text))[:_MAX_PAGE_CHARS]
    except Exception as exc:  # noqa: BLE001
        logger.warning("page_fetch_failed", url=url[:120], error=str(exc)[:160])
        return ""


# ---------------------------------------------------------------------------
# arXiv (Research) — public Atom API, no key
# ---------------------------------------------------------------------------


async def search_arxiv(client: httpx.AsyncClient, query: str, max_results: int) -> list[Finding]:
    try:
        r = await client.get(
            "https://export.arxiv.org/api/query",
            params={"search_query": f"all:{query}", "start": 0, "max_results": max_results},
        )
        r.raise_for_status()
        root = ET.fromstring(r.text)
        out: list[Finding] = []
        for entry in root.findall("atom:entry", _ATOM_NS):
            title = (entry.findtext("atom:title", default="", namespaces=_ATOM_NS) or "").strip()
            url = (entry.findtext("atom:id", default="", namespaces=_ATOM_NS) or "").strip()
            summary = (
                entry.findtext("atom:summary", default="", namespaces=_ATOM_NS) or ""
            ).strip()
            if not title or not url:
                continue
            snippet = " ".join(summary.split())[:280]
            src = Source(title=title, url=url, tier=1, kind="arxiv")
            out.append(Finding(src, f"{title}: {snippet} (source: {url})"))
        return out
    except Exception as exc:  # noqa: BLE001
        logger.warning("arxiv_search_failed", error=str(exc)[:200])
        return []


# ---------------------------------------------------------------------------
# GitHub search (CTO/Research) — public REST API, unauthenticated
# ---------------------------------------------------------------------------


async def search_github(client: httpx.AsyncClient, query: str, max_results: int) -> list[Finding]:
    try:
        r = await client.get(
            "https://api.github.com/search/repositories",
            params={"q": query, "sort": "stars", "per_page": max_results},
            headers={"Accept": "application/vnd.github+json"},
        )
        r.raise_for_status()
        out: list[Finding] = []
        for item in r.json().get("items", []):
            name = str(item.get("full_name") or "").strip()
            url = str(item.get("html_url") or "").strip()
            if not name or not url:
                continue
            stars = item.get("stargazers_count", 0)
            desc = str(item.get("description") or "").strip()
            src = Source(title=name, url=url, tier=1, kind="github")
            out.append(Finding(src, f"{name} ({stars} stars): {desc} (source: {url})"))
        return out
    except Exception as exc:  # noqa: BLE001
        logger.warning("github_search_failed", error=str(exc)[:200])
        return []


# ---------------------------------------------------------------------------
# Hacker News (Marketing/Research) — Algolia's public HN search API, no key
# ---------------------------------------------------------------------------


async def search_hackernews(
    client: httpx.AsyncClient, query: str, max_results: int
) -> list[Finding]:
    try:
        r = await client.get(
            "https://hn.algolia.com/api/v1/search",
            params={"query": query, "tags": "story", "hitsPerPage": max_results},
        )
        r.raise_for_status()
        out: list[Finding] = []
        for hit in r.json().get("hits", []):
            title = str(hit.get("title") or "").strip()
            if not title:
                continue
            fallback_url = f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            url = str(hit.get("url") or "").strip() or fallback_url
            points = hit.get("points", 0)
            src = Source(title=title, url=url, tier=3, kind="hackernews")
            text = f"{title} ({points} pts, Hacker News discussion) (source: {url})"
            out.append(Finding(src, text))
        return out
    except Exception as exc:  # noqa: BLE001
        logger.warning("hackernews_search_failed", error=str(exc)[:200])
        return []
