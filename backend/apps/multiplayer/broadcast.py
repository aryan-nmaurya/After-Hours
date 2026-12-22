from __future__ import annotations

import json

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from rest_framework.utils.encoders import JSONEncoder

from apps.game_sessions.serializers import GameSessionSnapshotSerializer


def broadcast_room_event(session, event_type: str, extra: dict | None = None) -> None:
    room = getattr(session, "room", None)
    if not room or not room.is_active:
        return
    channel_layer = get_channel_layer()
    if not channel_layer:
        return
    raw_payload = {
        "session": GameSessionSnapshotSerializer(session).data,
        **(extra or {}),
    }
    payload = json.loads(json.dumps(raw_payload, cls=JSONEncoder))
    try:
        async_to_sync(channel_layer.group_send)(
            f"room_{room.code.upper()}",
            {
                "type": "room_event",
                "event_type": event_type,
                "payload": payload,
            },
        )
    except Exception:
        # Never block authoritative session transitions if WS layer is unreachable
        pass
