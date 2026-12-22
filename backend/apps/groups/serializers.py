from django.db import transaction
from rest_framework import serializers

from apps.groups.models import GroupMembership, SavedGroup
from apps.players.models import PlayerProfile
from apps.players.serializers import PlayerProfileSerializer


class SavedGroupSerializer(serializers.ModelSerializer):
    players = serializers.SerializerMethodField()
    player_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False,
        default=list,
    )

    class Meta:
        model = SavedGroup
        fields = [
            "id",
            "name",
            "default_config",
            "players",
            "player_ids",
            "last_used_at",
            "is_archived",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "players", "last_used_at", "created_at", "updated_at"]

    def get_players(self, obj):
        memberships = obj.memberships.select_related("player").order_by("sort_order")
        return PlayerProfileSerializer([m.player for m in memberships], many=True).data

    def validate_default_config(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Expected a configuration object.")
        return {**value, "locale": "en"} if "locale" in value else value

    def validate_player_ids(self, value):
        request = self.context.get("request")
        if not request:
            return value
        owned_count = PlayerProfile.objects.filter(
            owner=request.user,
            id__in=value,
            is_archived=False,
        ).count()
        if owned_count != len(set(value)):
            raise serializers.ValidationError("All players must belong to your workspace.")
        return value

    def create(self, validated_data):
        player_ids = validated_data.pop("player_ids", [])
        with transaction.atomic():
            group = SavedGroup.objects.create(**validated_data)
            for idx, pid in enumerate(dict.fromkeys(player_ids)):
                GroupMembership.objects.create(group=group, player_id=pid, sort_order=idx)
        return group

    def update(self, instance, validated_data):
        player_ids = validated_data.pop("player_ids", None)
        with transaction.atomic():
            for attr, val in validated_data.items():
                setattr(instance, attr, val)
            instance.save()
            if player_ids is not None:
                instance.memberships.all().delete()
                for idx, pid in enumerate(dict.fromkeys(player_ids)):
                    GroupMembership.objects.create(group=instance, player_id=pid, sort_order=idx)
        return instance
