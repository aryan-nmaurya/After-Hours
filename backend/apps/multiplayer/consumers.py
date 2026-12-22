import json
from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.utils import timezone
from rest_framework.utils.encoders import JSONEncoder

from apps.game_sessions.serializers import GameSessionSnapshotSerializer
from apps.multiplayer.models import Room


@database_sync_to_async
def _authorize_ws_and_snapshot(
    code: str,
    *,
    token: str | None = None,
    display_token: str | None = None,
    user=None,
) -> dict | None:
    room = (
        Room.objects.filter(code=code.upper(), is_active=True, expires_at__gt=timezone.now())
        .select_related("session")
        .first()
    )
    if not room:
        return None

    authorized = False
    if token and room.participants.filter(participant_token=token).exists():
        authorized = True
    elif display_token and display_token == room.display_token:
        authorized = True
    elif user and getattr(user, "is_authenticated", False) and room.session.owner_id == user.id:
        authorized = True

    if not authorized:
        return None

    raw = {
        "code": room.code,
        "session": GameSessionSnapshotSerializer(room.session).data,
    }
    return json.loads(json.dumps(raw, cls=JSONEncoder))


class RoomConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.room_code = self.scope["url_route"]["kwargs"]["code"].upper()
        self.authenticated = False

        # Reject any secret token passed in URL query string to prevent log/history leakage
        qs = parse_qs(self.scope.get("query_string", b"").decode("utf-8"))
        if "token" in qs or "display_token" in qs:
            await self.close(code=4400)
            return

        headers = {
            k.decode("latin1").lower(): v.decode("latin1")
            for k, v in self.scope.get("headers", [])
        }
        hdr_token = headers.get("x-room-participant-token")
        hdr_display = headers.get("x-room-display-token")
        user = self.scope.get("user")

        await self.accept()

        # Optional immediate header/session auth; otherwise client must send authenticate frame
        if hdr_token or hdr_display or (user and getattr(user, "is_authenticated", False)):
            snapshot = await _authorize_ws_and_snapshot(
                self.room_code,
                token=hdr_token,
                display_token=hdr_display,
                user=user,
            )
            if snapshot:
                await self._join_and_send_snapshot(snapshot)
                return
            await self.close(code=4403)

    async def _join_and_send_snapshot(self, snapshot: dict):
        self.authenticated = True
        self.group_name = f"room_{self.room_code}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.send_json({"type": "snapshot", "payload": snapshot})

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        event_type = content.get("type")
        if event_type == "authenticate":
            snapshot = await _authorize_ws_and_snapshot(
                self.room_code,
                token=content.get("token"),
                display_token=content.get("display_token"),
                user=self.scope.get("user"),
            )
            if not snapshot:
                await self.close(code=4403)
                return
            await self._join_and_send_snapshot(snapshot)
            return

        if not self.authenticated:
            await self.close(code=4403)
            return

        if event_type == "ping":
            await self.send_json({"type": "pong"})

    async def room_event(self, event):
        if not self.authenticated:
            return
        payload = dict(event.get("payload", {}))
        payload.pop("private_state", None)
        await self.send_json({"type": event["event_type"], "payload": payload})
