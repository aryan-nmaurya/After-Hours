import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class SessionStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    READY = "READY", "Ready"
    ACTIVE = "ACTIVE", "Active"
    PAUSED = "PAUSED", "Paused"
    COMPLETED = "COMPLETED", "Completed"
    ABANDONED = "ABANDONED", "Abandoned"


class RoundStatus(models.TextChoices):
    SELECTING = "SELECTING", "Selecting"
    PRESENTED = "PRESENTED", "Presented"
    COLLECTING = "COLLECTING", "Collecting"
    REVEAL = "REVEAL", "Reveal"
    COMPLETED = "COMPLETED", "Completed"
    SKIPPED = "SKIPPED", "Skipped"


class GameSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="game_sessions",
    )
    saved_group = models.ForeignKey(
        "groups.SavedGroup",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sessions",
    )
    status = models.CharField(
        max_length=16,
        choices=SessionStatus.choices,
        default=SessionStatus.DRAFT,
        db_index=True,
    )
    device_mode = models.CharField(max_length=24, default="pass_the_phone")
    maturity_mode = models.CharField(max_length=16, default="normal")
    locale = models.CharField(max_length=16, default="en")
    rotation_mode = models.CharField(max_length=16, default="single")
    round_limit = models.PositiveIntegerField(null=True, blank=True)
    current_round_number = models.PositiveIntegerField(default=0)
    current_game_slug = models.SlugField(max_length=48, null=True, blank=True)
    state_revision = models.PositiveIntegerField(default=1)
    client_session_id = models.CharField(max_length=96, null=True, blank=True, db_index=True)
    random_seed = models.CharField(max_length=64, default="")
    configuration = models.JSONField(default=dict, blank=True)
    engine_state = models.JSONField(default=dict, blank=True)
    declined_template_ids = models.JSONField(default=list, blank=True)
    declined_contact_types = models.JSONField(default=list, blank=True)
    couple_exposure_counts = models.JSONField(default=dict, blank=True)
    recent_topics = models.JSONField(default=list, blank=True)
    recent_intensities = models.JSONField(default=list, blank=True)
    mood_mode = models.CharField(max_length=16, default="single")
    selected_moods = models.JSONField(default=list, blank=True)
    recent_moods = models.JSONField(default=list, blank=True)
    mood_exposure_counts = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "client_session_id"],
                condition=Q(client_session_id__isnull=False),
                name="uniq_owner_client_session_id",
            )
        ]


class SessionPlayer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        GameSession,
        on_delete=models.CASCADE,
        related_name="players",
    )
    source_profile = models.ForeignKey(
        "players.PlayerProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="session_appearances",
    )
    display_name = models.CharField(max_length=60)
    age_snapshot = models.PositiveSmallIntegerField(null=True, blank=True)
    age_band_snapshot = models.CharField(max_length=16, default="unknown")
    adult_confirmed = models.BooleanField(default=False)
    comfort_boundaries_snapshot = models.JSONField(default=dict, blank=True)
    turn_count = models.PositiveIntegerField(default=0)
    targeted_count = models.PositiveIntegerField(default=0)
    score = models.IntegerField(default=0)
    seat_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["seat_order", "id"]


class GameRound(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        GameSession,
        on_delete=models.CASCADE,
        related_name="rounds",
    )
    round_number = models.PositiveIntegerField()
    game_slug = models.SlugField(max_length=48)
    status = models.CharField(
        max_length=16,
        choices=RoundStatus.choices,
        default=RoundStatus.SELECTING,
    )
    template = models.ForeignKey(
        "content.QuestionTemplate",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    active_player = models.ForeignKey(
        SessionPlayer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="active_rounds",
    )
    target_player = models.ForeignKey(
        SessionPlayer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="targeted_rounds",
    )
    rendered_payload = models.JSONField(default=dict, blank=True)
    public_state = models.JSONField(default=dict, blank=True)
    private_state = models.JSONField(default=dict, blank=True)
    deadline_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["round_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "round_number"],
                name="uniq_session_round_number",
            )
        ]


class RoundAction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    round = models.ForeignKey(
        GameRound,
        on_delete=models.CASCADE,
        related_name="actions",
    )
    session_player = models.ForeignKey(
        SessionPlayer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    action_type = models.CharField(max_length=32)
    payload = models.JSONField(default=dict, blank=True)
    idempotency_key = models.CharField(max_length=96)
    sequence_number = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["round", "idempotency_key"],
                name="uniq_round_idempotency_key",
            )
        ]


class Vote(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    round = models.ForeignKey(
        GameRound,
        on_delete=models.CASCADE,
        related_name="votes",
    )
    voter = models.ForeignKey(
        SessionPlayer,
        on_delete=models.CASCADE,
        related_name="votes_cast",
    )
    target_player = models.ForeignKey(
        SessionPlayer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="votes_received",
    )
    choice_value = models.CharField(max_length=120, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["round", "voter"], name="uniq_round_voter"),
        ]
