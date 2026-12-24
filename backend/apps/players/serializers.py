from rest_framework import serializers

from apps.players.models import AgeBand, PlayerProfile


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

    def update(self, instance, validated_data):
        # The model derives the age band from the age, so removing the age has to reset it explicitly.
        if "age" in validated_data and validated_data["age"] is None:
            validated_data["age_band"] = AgeBand.UNKNOWN
            validated_data["adult_verified"] = False
        return super().update(instance, validated_data)

    def validate_age(self, value):
        if value is not None and (value < 5 or value > 120):
            raise serializers.ValidationError("Age must be between 5 and 120.")
        return value
