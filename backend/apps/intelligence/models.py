import uuid

from django.conf import settings
from django.db import models


class GenerationJob(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    game_id = models.SlugField(max_length=48)
    prompt_kind = models.CharField(max_length=32)
    maturity_bucket = models.CharField(max_length=16)
    content_pack = models.CharField(max_length=32, default="core_20k")
    adult_category = models.CharField(max_length=48, blank=True, default="")
    target_count = models.PositiveIntegerField(default=25)
    batch_size = models.PositiveSmallIntegerField(default=25)
    status = models.CharField(max_length=20, default="pending")
    created_drafts_count = models.PositiveIntegerField(default=0)
    duplicate_count = models.PositiveIntegerField(default=0)
    rejected_count = models.PositiveIntegerField(default=0)
    cursor_state = models.JSONField(default=dict, blank=True)
    rejection_log = models.JSONField(default=list, blank=True)
    last_error = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]


class AIUsageLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    model_name = models.CharField(max_length=64)
    prompt_tokens = models.PositiveIntegerField(default=0)
    completion_tokens = models.PositiveIntegerField(default=0)
    total_tokens = models.PositiveIntegerField(default=0)
    estimated_cost_usd = models.FloatField(default=0.0)
    latency_ms = models.PositiveIntegerField(default=0)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class AIBudgetLedger(models.Model):
    budget_date = models.DateField(primary_key=True)
    reserved_tokens = models.PositiveIntegerField(default=0)
    committed_tokens = models.PositiveIntegerField(default=0)
    reserved_usd = models.FloatField(default=0.0)
    committed_usd = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)


class ContentQualityEvaluation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        "content.QuestionTemplate",
        on_delete=models.CASCADE,
        related_name="quality_evaluations",
    )
    rubric_version = models.CharField(max_length=16, default="v2")
    generator_model = models.CharField(max_length=64, default="")
    evaluator_model = models.CharField(max_length=64, default="")
    editor_model = models.CharField(max_length=64, blank=True, default="")
    # 15 calibrated dimensions (1..10)
    dimension_scores = models.JSONField(default=dict, blank=True)
    min_dimension_score = models.FloatField(default=0.0)
    overall_score = models.FloatField(default=0.0)
    # Adversarial critic failure assessment
    adversarial_passed = models.BooleanField(default=False)
    adversarial_verdict = models.CharField(max_length=24, default="discard")
    adversarial_flags = models.JSONField(default=list, blank=True)
    # Localization independent quality scores
    localization_scores = models.JSONField(default=dict, blank=True)
    # Lifecycle & revision telemetry
    revision_count = models.PositiveSmallIntegerField(default=0)
    revision_notes = models.TextField(blank=True, default="")
    rejection_reasons = models.JSONField(default=list, blank=True)
    passed_all_gates = models.BooleanField(default=False, db_index=True)
    stage_log = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]


class PlaytestFeedback(models.Model):
    """Anonymous entertainment & calibration feedback (stores zero private player disclosures)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        "content.QuestionTemplate",
        on_delete=models.CASCADE,
        related_name="playtest_feedback",
    )
    locale = models.CharField(max_length=16, default="en")
    group_composition = models.CharField(max_length=48, blank=True, default="mixed")
    entertaining_score = models.PositiveSmallIntegerField(default=5)  # 1..10
    created_reaction = models.BooleanField(default=True)
    matched_mood = models.BooleanField(default=True)
    felt_repetitive = models.BooleanField(default=False)
    natural_wording = models.BooleanField(default=True)
    relationship_comfortable = models.BooleanField(default=True)
    want_another_round = models.BooleanField(default=True)
    would_recommend = models.BooleanField(default=True)
    entertainment_answers = models.JSONField(default=dict, blank=True)
    reviewer_note = models.CharField(max_length=240, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
