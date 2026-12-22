import secrets
import uuid
from datetime import timedelta

from django.db import models
from django.utils import timezone


def _default_room_code():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(6))


def _default_expiry():
    return timezone.now() + timedelta(hours=12)


def _default_participant_token():
    return secrets.token_urlsafe(32)


class Room(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.OneToOneField(
        "game_sessions.GameSession",
        on_delete=models.CASCADE,
        related_name="room",
    )
    code = models.CharField(max_length=8, unique=True, default=_default_room_code)
    display_token = models.CharField(
        max_length=96,
        unique=True,
        default=_default_participant_token,
    )
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(default=_default_expiry)
    created_at = models.DateTimeField(auto_now_add=True)


class RoomParticipant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="participants")
    session_player = models.ForeignKey(
        "game_sessions.SessionPlayer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    display_name = models.CharField(max_length=60)
    participant_token = models.CharField(
        max_length=96,
        unique=True,
        default=_default_participant_token,
    )
    is_host = models.BooleanField(default=False)
    is_ready = models.BooleanField(default=False)
    last_seen_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
