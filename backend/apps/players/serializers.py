from rest_framework import serializers

from apps.players.models import PlayerProfile


class PlayerProfileSerializer(serializers.ModelSerializer):
    preferred_locale = serializers.CharField(read_only=True)

    class Meta:
        model = PlayerProfile
        fields = [
            "id",
            "display_name",
            "age",
            "age_band",
            "adult_verified",
            "avatar_token",
            "preferred_locale",
            "interests",
            "comfort_boundaries",
            "is_guest_profile",
            "is_archived",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_display_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Display name cannot be empty.")
        return cleaned

    def validate_age(self, value):
        if value is not None and (value < 5 or value > 120):
            raise serializers.ValidationError("Age must be between 5 and 120.")
        return value
