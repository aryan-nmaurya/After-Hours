from rest_framework import serializers

from apps.game_sessions.models import GameRound, GameSession, SessionPlayer
from apps.games.engines.base import RoundState
from apps.games.registry import get_engine


class SessionPlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = SessionPlayer
        fields = [
            "id",
            "source_profile_id",
            "display_name",
            "age_snapshot",
            "age_band_snapshot",
            "adult_confirmed",
            "turn_count",
            "targeted_count",
            "score",
            "seat_order",
            "is_active",
        ]


class GameRoundPublicSerializer(serializers.ModelSerializer):
    allowed_actions = serializers.SerializerMethodField()

    class Meta:
        model = GameRound
        fields = [
            "id",
            "round_number",
            "game_slug",
            "status",
            "active_player_id",
            "target_player_id",
            "rendered_payload",
            "public_state",
            "allowed_actions",
            "deadline_at",
        ]

    def get_allowed_actions(self, obj):
        if obj.rendered_payload.get("retired_language") and obj.status not in {"COMPLETED", "SKIPPED"}:
            return ["skip"]

        engine = get_engine(obj.game_slug)
        rs = RoundState(
            game_slug=obj.game_slug,
            status=obj.status,
            active_player_id=str(obj.active_player_id) if obj.active_player_id else None,
            target_player_id=str(obj.target_player_id) if obj.target_player_id else None,
            public_state=obj.public_state or {},
        )
        return engine.allowed_actions(rs)


class GameSessionSnapshotSerializer(serializers.ModelSerializer):
    players = SessionPlayerSerializer(many=True, read_only=True)
    current_round = serializers.SerializerMethodField()
    results = serializers.SerializerMethodField()

    class Meta:
        model = GameSession
        fields = [
            "id",
            "status",
            "device_mode",
            "maturity_mode",
            "locale",
            "rotation_mode",
            "mood_mode",
            "selected_moods",
            "round_limit",
            "current_round_number",
            "current_game_slug",
            "state_revision",
            "configuration",
            "players",
            "current_round",
            "results",
            "started_at",
            "completed_at",
            "created_at",
            "updated_at",
        ]

    def get_current_round(self, obj):
        r = obj.rounds.order_by("-round_number").first()
        return GameRoundPublicSerializer(r).data if r else None

    def get_results(self, obj):
        if obj.status != "COMPLETED":
            return None
        players = SessionPlayerSerializer(obj.players.all(), many=True).data
        ranked = sorted(players, key=lambda p: (-p["score"], p["seat_order"]))
        return {
            "rounds_played": obj.current_round_number,
            "leaderboard": ranked,
        }


class CreateSessionSerializer(serializers.Serializer):
    saved_group_id = serializers.UUIDField(required=False, allow_null=True)
    player_ids = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)
    guest_names = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    device_mode = serializers.ChoiceField(
        choices=["pass_the_phone", "multi_device", "tv_display"],
        default="pass_the_phone",
    )
    maturity_mode = serializers.ChoiceField(
        choices=["normal", "teen", "adult"],
        default="normal",
    )
    rotation_mode = serializers.ChoiceField(
        choices=["single", "random", "sequential", "weighted", "manual"],
        default="single",
    )
    round_limit = serializers.IntegerField(min_value=1, max_value=200, required=False, allow_null=True)
    selected_games = serializers.ListField(child=serializers.SlugField(), required=False)
    mood_mode = serializers.ChoiceField(
        choices=["single", "mix", "surprise"],
        default="single",
    )
    selected_moods = serializers.ListField(child=serializers.CharField(), required=False)
    moods = serializers.ListField(child=serializers.CharField(), required=False)
    max_intensity = serializers.IntegerField(min_value=1, max_value=5, required=False)
    configuration = serializers.DictField(required=False, default=dict)


class SessionActionSerializer(serializers.Serializer):
    action_type = serializers.CharField(max_length=32)
    actor_id = serializers.UUIDField(required=False, allow_null=True)
    payload = serializers.DictField(required=False, default=dict)
    expected_revision = serializers.IntegerField(required=False, allow_null=True)
    idempotency_key = serializers.CharField(max_length=96, required=False, allow_null=True)
