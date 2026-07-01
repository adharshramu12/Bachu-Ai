"""Knowledge Router tests — source tiering, adapter parsing, role access.

No live network: adapters take an ``httpx.AsyncClient`` we build with a
``MockTransport`` returning canned fixture responses.
"""

from __future__ import annotations

import httpx

from app.services.knowledge.adapters import (
    search_arxiv,
    search_github,
    search_hackernews,
    tier_for,
)
from app.services.knowledge.router import ROLE_SOURCES, gather_for_role

_ARXIV_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/1234.5678v1</id>
    <title>A Great Paper About Testing</title>
    <summary>This paper is about testing things thoroughly and well.</summary>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/8765.4321v2</id>
    <title>Another Paper</title>
    <summary>More summary text here for the second entry.</summary>
  </entry>
</feed>
"""

_GITHUB_JSON = {
    "items": [
        {
            "full_name": "octo/repo",
            "html_url": "https://github.com/octo/repo",
            "stargazers_count": 42,
            "description": "A test repo",
        }
    ]
}

_HN_JSON = {
    "hits": [
        {
            "title": "Show HN: cool thing",
            "url": "https://example.com/cool",
            "points": 100,
            "objectID": "123",
        },
        {"title": "No URL story", "url": "", "points": 5, "objectID": "456"},
    ]
}


def _client_for(handler) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def test_tier_for_classifies_known_domains() -> None:
    assert tier_for("https://arxiv.org/abs/1234.5678") == 1
    assert tier_for("https://github.com/octo/repo") == 1
    assert tier_for("https://en.wikipedia.org/wiki/Python") == 1
    assert tier_for("https://www.epa.gov/rules") == 1
    assert tier_for("https://news.ycombinator.com/item?id=1") == 3
    assert tier_for("https://www.reddit.com/r/programming") == 3
    assert tier_for("https://www.some-random-blog.example/post") == 2


async def test_search_arxiv_parses_atom_feed() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "export.arxiv.org" in str(request.url)
        return httpx.Response(200, text=_ARXIV_ATOM)

    async with _client_for(handler) as client:
        findings = await search_arxiv(client, "testing", max_results=2)

    assert len(findings) == 2
    assert findings[0].source.tier == 1
    assert findings[0].source.kind == "arxiv"
    assert findings[0].source.url == "http://arxiv.org/abs/1234.5678v1"
    assert "Great Paper About Testing" in findings[0].text


async def test_search_github_parses_repo_results() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "api.github.com/search/repositories" in str(request.url)
        return httpx.Response(200, json=_GITHUB_JSON)

    async with _client_for(handler) as client:
        findings = await search_github(client, "conversational ai", max_results=3)

    assert len(findings) == 1
    assert findings[0].source.url == "https://github.com/octo/repo"
    assert findings[0].source.tier == 1
    assert findings[0].source.kind == "github"
    assert "42 stars" in findings[0].text


async def test_search_hackernews_skips_entries_without_a_title_and_defaults_url() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "hn.algolia.com" in str(request.url)
        return httpx.Response(200, json=_HN_JSON)

    async with _client_for(handler) as client:
        findings = await search_hackernews(client, "ai agents", max_results=3)

    assert len(findings) == 2
    assert findings[0].source.tier == 3
    assert findings[0].source.kind == "hackernews"
    assert findings[0].source.url == "https://example.com/cool"
    # The second hit has no url in the fixture -> falls back to the HN item link.
    assert findings[1].source.url == "https://news.ycombinator.com/item?id=456"


def test_adapter_failure_never_raises() -> None:
    async def _run() -> None:
        def handler(_request: httpx.Request) -> httpx.Response:
            return httpx.Response(500)

        async with _client_for(handler) as client:
            assert await search_arxiv(client, "x", 3) == []
            assert await search_github(client, "x", 3) == []
            assert await search_hackernews(client, "x", 3) == []

    import asyncio

    asyncio.run(_run())


def test_role_sources_match_spec_access_matrix() -> None:
    assert ROLE_SOURCES["research"] == ("web", "wikipedia", "arxiv", "github", "hackernews")
    assert ROLE_SOURCES["cto"] == ("web", "github")
    assert ROLE_SOURCES["marketing"] == ("web", "hackernews")
    assert ROLE_SOURCES["finance"] == ("web",)
    assert ROLE_SOURCES["legal"] == ("web",)


async def test_gather_for_role_returns_none_for_unknown_role(monkeypatch) -> None:
    # An unmapped role (e.g. "ceo") gets no direct source access at all.
    assert await gather_for_role("ceo", "anything") is None
