from rest_framework import serializers

from apps.relationships.models import (
    ConfirmationState,
    PlayerRelationship,
    RelationshipType,
    VisibilityChoices,
)


class PlayerRelationshipSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlayerRelationship
        fields = [
            "id",
            "player_a",
            "player_b",
            "label_a_to_b",
            "label_b_to_a",
            "additional_labels",
            "confirmation_state",
            "visibility",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class BulkRelationshipItemSerializer(serializers.Serializer):
    player_a = serializers.UUIDField()
    player_b = serializers.UUIDField()
    label_a_to_b = serializers.ChoiceField(choices=RelationshipType.choices)
    label_b_to_a = serializers.ChoiceField(choices=RelationshipType.choices, required=False)
    additional_labels = serializers.ListField(
        child=serializers.ChoiceField(choices=RelationshipType.choices),
        required=False,
        default=list,
    )
    confirmation_state = serializers.ChoiceField(
        choices=ConfirmationState.choices,
        required=False,
    )
    visibility = serializers.ChoiceField(
        choices=VisibilityChoices.choices,
        required=False,
        default=VisibilityChoices.GROUP,
    )


class BulkRelationshipSerializer(serializers.Serializer):
    relationships = BulkRelationshipItemSerializer(many=True)
