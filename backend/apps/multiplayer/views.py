from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.game_sessions.models import GameSession
from apps.game_sessions.serializers import GameSessionSnapshotSerializer, SessionActionSerializer
from apps.game_sessions.services import apply_round_action
from apps.multiplayer.broadcast import broadcast_room_event
from apps.multiplayer.models import Room, RoomParticipant


def _authorize_room_access(request, room: Room) -> RoomParticipant | None:
    token = request.headers.get("X-Room-Participant-Token")
    if token:
        return room.participants.filter(participant_token=token).first()
    if request.user.is_authenticated and room.session.owner_id == request.user.id:
        return room.participants.filter(is_host=True).first()
    return None


def _authorize_display_access(request, room: Room) -> bool:
    display_token = request.headers.get("X-Room-Display-Token")
    if display_token and display_token == room.display_token:
        return True
    if request.user.is_authenticated and room.session.owner_id == request.user.id:
        return True
    return False


class RoomCreateView(APIView):
    def post(self, request):
        session_id = request.data.get("session_id")
        session = GameSession.objects.filter(id=session_id, owner=request.user).first()
        if not session:
            return Response({"detail": "Session not found."}, status=status.HTTP_404_NOT_FOUND)
        room, _created = Room.objects.get_or_create(session=session)
        host_participant, _ = RoomParticipant.objects.get_or_create(
            room=room,
            is_host=True,
            defaults={"display_name": request.user.display_name},
        )
        return Response(
            {
                "code": room.code,
                "expires_at": room.expires_at.isoformat(),
                "participant_token": host_participant.participant_token,
                "display_token": room.display_token,
                "session_id": str(session.id),
            },
            status=status.HTTP_201_CREATED,
        )


class RoomJoinView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        code = str(request.data.get("code", "")).strip().upper()
        display_name = str(request.data.get("display_name", "")).strip()[:60]
        if not code or not display_name:
            return Response(
                {"detail": "Room code and display_name are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        room = (
            Room.objects.filter(code=code, is_active=True, expires_at__gt=timezone.now())
            .select_related("session")
            .first()
        )
        if not room:
            return Response({"detail": "Room not found or expired."}, status=status.HTTP_404_NOT_FOUND)
        sp = room.session.players.filter(display_name__iexact=display_name).first()
        participant = RoomParticipant.objects.create(
            room=room,
            session_player=sp,
            display_name=display_name,
            is_host=False,
            is_ready=True,
        )
        broadcast_room_event(
            room.session,
            "participant_joined",
            {"participant": {"id": str(participant.id), "display_name": participant.display_name}},
        )
        return Response(
            {
                "code": room.code,
                "participant_id": str(participant.id),
                "session_player_id": str(sp.id) if sp else None,
                "participant_token": participant.participant_token,
                "session": GameSessionSnapshotSerializer(room.session).data,
            }
        )


class RoomDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, code: str):
        room = (
            Room.objects.filter(code=code.upper(), is_active=True, expires_at__gt=timezone.now())
            .select_related("session")
            .first()
        )
        if not room:
            return Response({"detail": "Room not found or expired."}, status=status.HTTP_404_NOT_FOUND)

        is_display = request.query_params.get("display") == "1"
        participant = _authorize_room_access(request, room)
        if is_display:
            if not participant and not _authorize_display_access(request, room):
                return Response(
                    {"detail": "Display authorization required."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        elif not participant:
            return Response({"detail": "Room token required."}, status=status.HTTP_403_FORBIDDEN)

        participants = [
            {
                "id": str(p.id),
                "display_name": p.display_name,
                "is_host": p.is_host,
                "is_ready": p.is_ready,
            }
            for p in room.participants.all()
        ]
        return Response(
            {
                "code": room.code,
                "participants": participants,
                "session": GameSessionSnapshotSerializer(room.session).data,
            }
        )


class RoomReadyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, code: str):
        room = (
            Room.objects.filter(code=code.upper(), is_active=True, expires_at__gt=timezone.now())
            .select_related("session")
            .first()
        )
        if not room:
            return Response({"detail": "Room not found or expired."}, status=status.HTTP_404_NOT_FOUND)
        participant = _authorize_room_access(request, room)
        if not participant:
            return Response({"detail": "Room token required."}, status=status.HTTP_403_FORBIDDEN)
        participant.is_ready = bool(request.data.get("is_ready", True))
        participant.save(update_fields=["is_ready", "last_seen_at"])
        broadcast_room_event(
            room.session,
            "participant_ready",
            {"participant_id": str(participant.id), "is_ready": participant.is_ready},
        )
        return Response({"id": str(participant.id), "is_ready": participant.is_ready})


class RoomActionView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, code: str):
        room = (
            Room.objects.filter(code=code.upper(), is_active=True, expires_at__gt=timezone.now())
            .select_related("session")
            .first()
        )
        if not room:
            return Response({"detail": "Room not found or expired."}, status=status.HTTP_404_NOT_FOUND)
        participant = _authorize_room_access(request, room)
        if not participant:
            return Response({"detail": "Room token required."}, status=status.HTTP_403_FORBIDDEN)

        serializer = SessionActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # A secret belongs to the player whose turn it is; other phones may only guess.
        secret_actions = {"submit_statements", "submit_secret_answer"}
        if serializer.validated_data["action_type"] in secret_actions and not participant.is_host:
            current = room.session.rounds.order_by("-round_number").first()
            if not current or participant.session_player_id != current.active_player_id:
                return Response(
                    {"detail": "Only the player whose turn it is can do that."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        actor_id = (
            str(participant.session_player_id)
            if participant.session_player_id
            else (
                str(serializer.validated_data["actor_id"])
                if (participant.is_host and serializer.validated_data.get("actor_id"))
                else str(participant.id)
            )
        )

        updated = apply_round_action(
            room.session,
            action_type=serializer.validated_data["action_type"],
            actor_id=actor_id,
            payload=serializer.validated_data.get("payload") or {},
            expected_revision=serializer.validated_data.get("expected_revision"),
            idempotency_key=serializer.validated_data.get("idempotency_key"),
        )
        return Response(GameSessionSnapshotSerializer(updated).data)
