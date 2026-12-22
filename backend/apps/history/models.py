import uuid

from django.db import models
from django.db.models import Q


class QuestionExposure(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        "game_sessions.GameSession",
        on_delete=models.CASCADE,
        related_name="exposures",
    )
    player = models.ForeignKey(
        "players.PlayerProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="exposures",
    )
    template = models.ForeignKey(
        "content.QuestionTemplate",
        on_delete=models.CASCADE,
        related_name="exposures",
    )
    cluster_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    exposed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["session", "template"],
                condition=Q(template__isnull=False),
                name="uniq_session_master_template",
            ),
        ]
        indexes = [
            models.Index(fields=["session", "template"]),
            models.Index(fields=["session", "cluster_id"]),
            models.Index(fields=["player", "exposed_at"]),
        ]
