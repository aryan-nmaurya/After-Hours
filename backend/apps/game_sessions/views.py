from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.content.retrieval import session_profiles
from apps.content.selector import cap_maturity
from apps.game_sessions.models import GameSession, SessionStatus
from apps.game_sessions.serializers import (
    CreateSessionSerializer,
    GameSessionSnapshotSerializer,
    SessionActionSerializer,
)
from apps.game_sessions.services import (
    add_player_to_session,
    apply_round_action,
    create_session_draft,
    decline_current_round,
    finish_session,
    pause_session,
    replay_session,
    resume_session,
    start_session,
    sync_offline_session,
    update_session_moods,
    validate_session_eligibility,
)
from apps.games.registry import list_game_definitions


class GameSessionViewSet(viewsets.ModelViewSet):
    serializer_class = GameSessionSnapshotSerializer
    # No PUT: a full replace would write status and maturity_mode without the eligibility checks.
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return GameSession.objects.filter(owner=self.request.user).prefetch_related(
            "players", "rounds"
        )

    def create(self, request, *args, **kwargs):
        serializer = CreateSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        session = create_session_draft(request.user, serializer.validated_data)
        return Response(
            GameSessionSnapshotSerializer(session).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(self, request, *args, **kwargs):
        session = self.get_object()
        if session.status not in {SessionStatus.DRAFT, SessionStatus.READY}:
            return Response(
                {"detail": "Only draft sessions can be modified during setup."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = request.data
        if "expected_revision" in data and data["expected_revision"] is not None:
            if int(data["expected_revision"]) != session.state_revision:
                return Response(
                    {
                        "detail": "Session state conflict.",
                        "current_revision": session.state_revision,
                    },
                    status=status.HTTP_409_CONFLICT,
                )
        for field in ("device_mode", "rotation_mode", "round_limit"):
            if field in data:
                setattr(session, field, data[field])
        if "configuration" in data and isinstance(data["configuration"], dict):
            cfg = dict(session.configuration or {})
            cfg.update(data["configuration"])
            session.configuration = cfg
        if "selected_games" in data:
            valid_slugs = {g["slug"] for g in list_game_definitions()}
            sel = list(data["selected_games"] or [])
            if not sel or any(g not in valid_slugs for g in sel):
                return Response(
                    {"detail": "selected_games must contain valid registered game slugs."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            cfg = dict(session.configuration or {})
            cfg["selected_games"] = sel
            session.configuration = cfg
        if "maturity_mode" in data:
            session.maturity_mode = cap_maturity(data["maturity_mode"], session_profiles(session))
        if "mood_mode" in data or "selected_moods" in data:
            update_session_moods(
                session,
                mood_mode=data.get("mood_mode"),
                selected_moods=data.get("selected_moods"),
            )
            return Response(GameSessionSnapshotSerializer(GameSession.objects.get(pk=session.pk)).data)
        session.state_revision += 1
        session.save()
        return Response(GameSessionSnapshotSerializer(session).data)

    @action(detail=True, methods=["post"], url_path="moods")
    def moods(self, request, pk=None):
        session = self.get_object()
        updated = update_session_moods(
            session,
            mood_mode=request.data.get("mood_mode"),
            selected_moods=request.data.get("selected_moods"),
        )
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="validate-eligibility")
    def validate_eligibility(self, request, pk=None):
        session = self.get_object()
        return Response({"games": validate_session_eligibility(session)})

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        session = start_session(self.get_object())
        return Response(GameSessionSnapshotSerializer(session).data)

    @action(detail=True, methods=["post"])
    def actions(self, request, pk=None):
        session = self.get_object()
        serializer = SessionActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = apply_round_action(
            session,
            action_type=serializer.validated_data["action_type"],
            actor_id=(
                str(serializer.validated_data["actor_id"])
                if serializer.validated_data.get("actor_id")
                else None
            ),
            payload=serializer.validated_data.get("payload") or {},
            expected_revision=serializer.validated_data.get("expected_revision"),
            idempotency_key=serializer.validated_data.get("idempotency_key"),
        )
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def skip(self, request, pk=None):
        session = self.get_object()
        updated = apply_round_action(
            session,
            action_type="skip",
            actor_id=None,
            payload={},
            expected_revision=request.data.get("expected_revision"),
            idempotency_key=request.data.get("idempotency_key"),
        )
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def pause(self, request, pk=None):
        updated = pause_session(self.get_object())
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def resume(self, request, pk=None):
        updated = resume_session(self.get_object())
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def finish(self, request, pk=None):
        updated = finish_session(self.get_object())
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def replay(self, request, pk=None):
        cloned = replay_session(self.get_object())
        return Response(
            GameSessionSnapshotSerializer(cloned).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def decline(self, request, pk=None):
        updated = decline_current_round(
            self.get_object(),
            expected_revision=request.data.get("expected_revision"),
            idempotency_key=request.data.get("idempotency_key"),
        )
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="add-player")
    def add_player(self, request, pk=None):
        player_id = request.data.get("player_id")
        if not player_id:
            return Response({"detail": "player_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        updated = add_player_to_session(self.get_object(), player_id=str(player_id))
        return Response(GameSessionSnapshotSerializer(updated).data)

    @action(detail=False, methods=["post"], url_path="sync-offline")
    def sync_offline(self, request):
        session, created = sync_offline_session(request.user, request.data)
        return Response(
            GameSessionSnapshotSerializer(session).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
