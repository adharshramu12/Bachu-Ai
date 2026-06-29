"""Realtime mission stream.

On connect: replay the persisted timeline (so late joiners and reconnects see
the whole run), then forward live events from the bus, de-duped by ``seq``.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.logging import get_logger
from app.db.session import get_sessionmaker
from app.repositories.event import EventRepository
from app.services.bus import channel_for, get_event_bus

logger = get_logger("ws")

router = APIRouter()


@router.websocket("/ws/missions/{mission_id}")
async def mission_stream(websocket: WebSocket, mission_id: uuid.UUID) -> None:
    await websocket.accept()
    bus = get_event_bus()

    last_seq = 0
    try:
        # 1) Replay persisted timeline.
        sessionmaker = get_sessionmaker()
        async with sessionmaker() as session:
            events = await EventRepository(session).list_by_mission(mission_id)
        for event in events:
            payload = dict(event.payload)
            last_seq = max(last_seq, int(payload.get("seq", 0)))
            await websocket.send_json(payload)

        # 2) Forward live events (skip anything already replayed).
        async for live in bus.subscribe(channel_for(str(mission_id))):
            if int(live.get("seq", 0)) <= last_seq:
                continue
            last_seq = int(live.get("seq", 0))
            await websocket.send_json(live)
    except WebSocketDisconnect:
        return
    except Exception as exc:  # noqa: BLE001 - never let a stream error crash the server
        logger.warning("ws_stream_error", mission_id=str(mission_id), error=str(exc)[:200])
        return
