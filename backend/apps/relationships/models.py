import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from apps.players.models import PlayerProfile


class RelationshipType(models.TextChoices):
    FRIENDS = "friends", "Friends"
    BEST_FRIENDS = "best_friends", "Best Friends"
    PARTNERS = "partners", "Partners"
    SPOUSES = "spouses", "Spouses"
    SIBLINGS = "siblings", "Siblings"
    PARENT_CHILD = "parent_child", "Parent -> Child"
    CHILD_PARENT = "child_parent", "Child -> Parent"
    RELATIVES = "relatives", "Relatives"
    COLLEAGUES = "colleagues", "Colleagues"
    ACQUAINTANCES = "acquaintances", "Acquaintances"
    UNSPECIFIED = "unspecified", "Unspecified"


class ConfirmationState(models.TextChoices):
    UNCONFIRMED = "unconfirmed", "Unconfirmed"
    CONFIRMED = "confirmed", "Confirmed"
    DECLINED = "declined", "Declined"


class VisibilityChoices(models.TextChoices):
    PRIVATE = "private", "Private"
    GROUP = "group", "Group"


SENSITIVE_RELATIONSHIPS = {RelationshipType.PARTNERS, RelationshipType.SPOUSES}
PROHIBITED_ROMANTIC_RELATIONSHIPS = {
    RelationshipType.SIBLINGS,
    RelationshipType.PARENT_CHILD,
    RelationshipType.CHILD_PARENT,
    RelationshipType.RELATIVES,
}
RECIPROCAL_DEFAULT = {
    RelationshipType.PARENT_CHILD: RelationshipType.CHILD_PARENT,
    RelationshipType.CHILD_PARENT: RelationshipType.PARENT_CHILD,
}


class PlayerRelationship(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="relationships",
    )
    player_a = models.ForeignKey(
        PlayerProfile,
        on_delete=models.CASCADE,
        related_name="relationships_as_a",
    )
    player_b = models.ForeignKey(
        PlayerProfile,
        on_delete=models.CASCADE,
        related_name="relationships_as_b",
    )
    label_a_to_b = models.CharField(
        max_length=24,
        choices=RelationshipType.choices,
        default=RelationshipType.UNSPECIFIED,
    )
    label_b_to_a = models.CharField(
        max_length=24,
        choices=RelationshipType.choices,
        default=RelationshipType.UNSPECIFIED,
    )
    additional_labels = models.JSONField(default=list, blank=True)
    confirmation_state = models.CharField(
        max_length=16,
        choices=ConfirmationState.choices,
        default=ConfirmationState.UNCONFIRMED,
    )
    visibility = models.CharField(
        max_length=16,
        choices=VisibilityChoices.choices,
        default=VisibilityChoices.GROUP,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "player_a", "player_b"],
                name="uniq_owner_player_pair",
            ),
            models.CheckConstraint(
                condition=~Q(player_a=F("player_b")),
                name="chk_distinct_pair_players",
            ),
        ]
        indexes = [
            models.Index(fields=["owner", "player_a", "player_b"]),
        ]

    def __str__(self):
        return f"{self.player_a_id} <-> {self.player_b_id}: {self.label_a_to_b}"
