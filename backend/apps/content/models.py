import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class MaturityBucket(models.TextChoices):
    NORMAL = "normal", "Normal (Family-Friendly)"
    TEEN = "teen", "Teen (13+)"
    ADULT = "adult", "Adult (18+)"


class ReviewStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    IN_REVIEW = "in_review", "In Review"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    RETIRED = "retired", "Retired"


class LifecycleState(models.TextChoices):
    GENERATED = "generated", "Generated"
    SCHEMA_VALIDATED = "schema_validated", "Schema Validated"
    SAFETY_VALIDATED = "safety_validated", "Safety Validated"
    DEDUPLICATED = "deduplicated", "Deduplicated"
    QUALITY_EVAL_PENDING = "quality_eval_pending", "Quality Evaluation Pending"
    REVISION_REQUIRED = "revision_required", "Revision Required"
    QUALITY_VALIDATED = "quality_validated", "Quality Validated"
    LOCALIZATION_VALIDATED = "localization_validated", "Localization Validated"
    HUMAN_REVIEW_PENDING = "human_review_pending", "Human Review Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    PUBLISHED = "published", "Published"
    RETIRED = "retired", "Retired"


class ProvenanceChoices(models.TextChoices):
    CURATED = "curated", "Curated Pilot"
    AGENT = "agent", "Direct Agent Authored"
    GEMINI = "gemini", "Gemini Generated"
    HYBRID = "hybrid", "Gemini + Edited"


class ContentPackChoices(models.TextChoices):
    CORE_20K = "core_20k", "Core 20K Library"
    ADULT_RELATIONSHIP_5K = "adult_relationship_5k", "5K Adult Relationship Expansion"


class TargetingTypeChoices(models.TextChoices):
    INDIVIDUAL = "INDIVIDUAL", "Individual"
    PAIR = "PAIR", "Pair"
    MULTI_PAIR = "MULTI_PAIR", "Multi-Pair"
    SUBGROUP = "SUBGROUP", "Subgroup"
    ALL_PLAYERS = "ALL_PLAYERS", "All Players"
    TEAM = "TEAM", "Team"
    COUPLE_VS_COUPLE = "COUPLE_VS_COUPLE", "Couple vs Couple"


class PhysicalContactChoices(models.TextChoices):
    NONE = "none", "None"
    LIGHT = "light", "Light Non-Intimate"
    HUG = "hug", "Hug"
    FOREHEAD_CHEEK_KISS = "forehead_cheek_kiss", "Forehead / Cheek Kiss"
    LIP_KISS = "lip_kiss", "Lip Kiss"


class QuestionTemplate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    canonical_key = models.CharField(max_length=120, unique=True)
    version = models.PositiveIntegerField(default=1)
    content_pack = models.CharField(
        max_length=32,
        choices=ContentPackChoices.choices,
        default=ContentPackChoices.CORE_20K,
        db_index=True,
    )
    adult_category = models.CharField(max_length=48, blank=True, default="", db_index=True)
    game_id = models.SlugField(max_length=48, db_index=True)
    prompt_kind = models.CharField(max_length=32, db_index=True)
    maturity_bucket = models.CharField(
        max_length=16,
        choices=MaturityBucket.choices,
        default=MaturityBucket.NORMAL,
        db_index=True,
    )
    minimum_age = models.PositiveSmallIntegerField(default=0)
    maximum_age_if_applicable = models.PositiveSmallIntegerField(null=True, blank=True)
    targeting_type = models.CharField(
        max_length=24,
        choices=TargetingTypeChoices.choices,
        default=TargetingTypeChoices.INDIVIDUAL,
        db_index=True,
    )
    min_eligible_pairs = models.PositiveSmallIntegerField(default=0)
    allowed_relationships = models.JSONField(default=list, blank=True)
    prohibited_relationships = models.JSONField(default=list, blank=True)
    targeting_roles = models.CharField(max_length=16, default="none")
    physical_contact_type = models.CharField(
        max_length=24,
        choices=PhysicalContactChoices.choices,
        default=PhysicalContactChoices.NONE,
    )
    romantic_contact = models.BooleanField(default=False)
    requires_mutual_willingness = models.BooleanField(default=False)
    privacy_level = models.CharField(max_length=24, default="public")
    group_size_min = models.PositiveSmallIntegerField(default=2)
    group_size_max = models.PositiveSmallIntegerField(default=20)
    primary_mood = models.CharField(max_length=24, default="funny", db_index=True)
    mood_tags = models.JSONField(default=list, blank=True)
    mood_weights = models.JSONField(default=dict, blank=True)
    surprise_eligible = models.BooleanField(default=True, db_index=True)
    entertainment_style = models.CharField(max_length=32, default="social_spark")
    intensity = models.PositiveSmallIntegerField(default=1, db_index=True)
    topic_tags = models.JSONField(default=list, blank=True)
    required_consent = models.JSONField(default=list, blank=True)
    device_modes = models.JSONField(default=list, blank=True)
    placeholders = models.JSONField(default=list, blank=True)
    option_schema = models.JSONField(default=dict, blank=True)
    timer_hint_seconds = models.PositiveSmallIntegerField(null=True, blank=True)
    provenance = models.CharField(
        max_length=16,
        choices=ProvenanceChoices.choices,
        default=ProvenanceChoices.CURATED,
    )
    review_status = models.CharField(
        max_length=16,
        choices=ReviewStatus.choices,
        default=ReviewStatus.DRAFT,
        db_index=True,
    )
    lifecycle_state = models.CharField(
        max_length=32,
        choices=LifecycleState.choices,
        default=LifecycleState.GENERATED,
        db_index=True,
    )
    quality_score = models.FloatField(null=True, blank=True, db_index=True)
    concept_family = models.CharField(max_length=48, blank=True, default="", db_index=True)
    opening_pattern = models.CharField(max_length=64, blank=True, default="", db_index=True)
    rubric_version = models.CharField(max_length=16, default="v2")
    safety_version = models.CharField(max_length=16, default="v2")
    canonical_hash = models.CharField(max_length=64, unique=True)
    semantic_cluster_id = models.CharField(max_length=64, default="", db_index=True)
    pack_version = models.CharField(max_length=24, default="pilot-1")
    is_synthetic = models.BooleanField(default=False, db_index=True)
    exposure_count = models.PositiveIntegerField(default=0)
    skip_count = models.PositiveIntegerField(default=0)
    decline_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["game_id", "review_status", "maturity_bucket", "intensity"]),
            models.Index(
                fields=["game_id", "maturity_bucket", "targeting_type", "intensity"],
                condition=Q(review_status="approved", is_synthetic=False),
                name="idx_approved_retrieval",
            ),
            # Covers the per-game approved counts shown in the game library.
            models.Index(
                fields=["review_status", "is_synthetic", "game_id", "maturity_bucket"],
                name="idx_library_counts",
            ),
            models.Index(
                fields=["game_id", "exposure_count", "id"],
                condition=Q(review_status="approved", is_synthetic=False),
                name="idx_approved_ordered_pool",
            ),
            models.Index(
                fields=["game_id", "primary_mood", "maturity_bucket", "intensity"],
                condition=Q(review_status="approved", is_synthetic=False),
                name="idx_approved_mood_pool",
            ),
            models.Index(fields=["content_pack", "review_status", "maturity_bucket"]),
        ]

    def __str__(self):
        return f"{self.canonical_key} [{self.review_status}]"


class QuestionLocalization(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        QuestionTemplate,
        on_delete=models.CASCADE,
        related_name="localizations",
    )
    locale = models.CharField(max_length=16, db_index=True)
    prompt_text = models.TextField()
    secondary_text = models.TextField(blank=True, default="")
    options_localized = models.JSONField(default=list, blank=True)
    review_status = models.CharField(
        max_length=16,
        choices=ReviewStatus.choices,
        default=ReviewStatus.DRAFT,
    )
    is_archived = models.BooleanField(default=False, db_index=True)
    version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["template", "locale", "version"],
                name="uniq_template_locale_version",
            ),
            models.CheckConstraint(
                condition=models.Q(locale="en"),
                name="only_english_localizations",
            ),
        ]


class ContentReview(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        QuestionTemplate,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    decision = models.CharField(max_length=16, choices=ReviewStatus.choices)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
