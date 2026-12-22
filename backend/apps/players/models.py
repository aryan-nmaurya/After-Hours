import uuid

from django.conf import settings
from django.db import models


class AgeBand(models.TextChoices):
    CHILD = "child", "Child (<13)"
    TEEN = "teen", "Teen (13-17)"
    ADULT = "adult", "Adult (18+)"
    UNKNOWN = "unknown", "Unknown"


class LocaleChoices(models.TextChoices):
    EN = "en", "English"


class PlayerProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="player_profiles",
    )
    display_name = models.CharField(max_length=60)
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    age_band = models.CharField(
        max_length=16,
        choices=AgeBand.choices,
        default=AgeBand.UNKNOWN,
    )
    adult_verified = models.BooleanField(default=False)
    avatar_token = models.CharField(max_length=32, default="violet-spark")
    preferred_locale = models.CharField(
        max_length=16,
        choices=LocaleChoices.choices,
        default=LocaleChoices.EN,
    )
    interests = models.JSONField(default=list, blank=True)
    comfort_boundaries = models.JSONField(default=dict, blank=True)
    is_guest_profile = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "display_name"]
        indexes = [
            models.Index(fields=["owner", "is_archived"]),
        ]

    def normalize_safety_fields(self):
        if self.age is not None:
            if self.age < 13:
                self.age_band = AgeBand.CHILD
            elif self.age < 18:
                self.age_band = AgeBand.TEEN
            else:
                self.age_band = AgeBand.ADULT

        # Hard safety rule: never allow adult_verified=True for minors or unknown age
        if self.age_band != AgeBand.ADULT or (self.age is not None and self.age < 18):
            self.adult_verified = False

        if not isinstance(self.comfort_boundaries, dict):
            self.comfort_boundaries = {}
        excluded = self.comfort_boundaries.get("excluded_topics", [])
        if not isinstance(excluded, list):
            excluded = []
        max_int = self.comfort_boundaries.get("max_intensity", 5)
        try:
            max_int = max(1, min(5, int(max_int)))
        except (TypeError, ValueError):
            max_int = 5
        self.comfort_boundaries = {
            "excluded_topics": [str(t).strip().lower() for t in excluded if str(t).strip()],
            "max_intensity": max_int,
            "allow_physical_contact": bool(self.comfort_boundaries.get("allow_physical_contact", True)),
        }

    def save(self, *args, **kwargs):
        self.normalize_safety_fields()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.display_name} ({self.age_band})"
