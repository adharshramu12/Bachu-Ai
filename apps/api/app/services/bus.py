"""Lightweight event bus for realtime mission streaming.

`publish` fans an event out to every subscriber of a channel; the WebSocket
endpoint subscribes per mission. Two backends:

- **RedisBus** when ``REDIS_URL`` is set (works across processes/instances).
- **InMemoryBus** otherwise (single-process; perfect for local dev + the demo,
  where the orchestrator task and the WS endpoint share one event loop).

Events are plain JSON-serializable dicts.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Any, Protocol

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("bus")

Event = dict[str, Any]


def channel_for(mission_id: str) -> str:
    return f"mission:{mission_id}"


class EventBus(Protocol):
    async def publish(self, channel: str, event: Event) -> None: ...
    def subscribe(self, channel: str) -> AsyncIterator[Event]: ...
    async def close(self) -> None: ...


class InMemoryBus:
    """Process-local pub/sub via per-channel asyncio queues."""

    def __init__(self) -> None:
        self._subscribers: dict[str, set[asyncio.Queue[Event]]] = {}

    async def publish(self, channel: str, event: Event) -> None:
        for queue in list(self._subscribers.get(channel, set())):
            queue.put_nowait(event)

    async def subscribe(self, channel: str) -> AsyncIterator[Event]:
        queue: asyncio.Queue[Event] = asyncio.Queue()
        self._subscribers.setdefault(channel, set()).add(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            subs = self._subscribers.get(channel)
            if subs is not None:
                subs.discard(queue)
                if not subs:
                    self._subscribers.pop(channel, None)

    async def close(self) -> None:
        self._subscribers.clear()


class RedisBus:
    """Cross-process pub/sub backed by Redis."""

    def __init__(self, url: str) -> None:
        import redis.asyncio as redis

        self._redis = redis.from_url(url, encoding="utf-8", decode_responses=True)

    async def publish(self, channel: str, event: Event) -> None:
        await self._redis.publish(channel, json.dumps(event))

    async def subscribe(self, channel: str) -> AsyncIterator[Event]:
        pubsub = self._redis.pubsub()
        await pubsub.subscribe(channel)
        try:
            async for message in pubsub.listen():
                if message.get("type") == "message":
                    yield json.loads(message["data"])
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.aclose()  # type: ignore[no-untyped-call]

    async def close(self) -> None:
        await self._redis.aclose()


_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    """Process-wide bus singleton chosen from settings."""
    global _bus
    if _bus is None:
        settings = get_settings()
        if settings.redis_url:
            logger.info("event_bus_backend", backend="redis")
            _bus = RedisBus(settings.redis_url)
        else:
            logger.info("event_bus_backend", backend="in-memory")
            _bus = InMemoryBus()
    return _bus


async def close_event_bus() -> None:
    global _bus
    if _bus is not None:
        await _bus.close()
        _bus = None
