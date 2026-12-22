from django.core.management.base import BaseCommand
from django.db import transaction

from apps.content.models import (
    ProvenanceChoices,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.mood_engine import MoodOrchestrationEngine
from apps.content.pilot_data import PILOT_PROMPTS
from apps.content.validators import compute_canonical_hash, compute_semantic_fingerprint
from apps.games.models import GameDefinition
from apps.games.registry import list_game_definitions


def seed_pilot_database() -> tuple[int, int]:
    games_synced = 0
    for item in list_game_definitions():
        GameDefinition.objects.update_or_create(
            slug=item["slug"],
            defaults={
                "name": item["name"],
                "tagline": item["tagline"],
                "description": item["description"],
                "min_players": item["min_players"],
                "max_players": item["max_players"],
                "supports_offline": item["supports_offline"],
                "supports_pass_and_play": item["supports_pass_and_play"],
                "supports_multi_device": item["supports_multi_device"],
                "supports_adult": item["supports_adult"],
                "accent_color": item["accent_color"],
                "is_active": True,
            },
        )
        games_synced += 1

    prompts_seeded = 0
    with transaction.atomic():
        for entry in PILOT_PROMPTS:
            c_hash = compute_canonical_hash(entry["game_id"], entry["en"])
            fingerprint = compute_semantic_fingerprint(entry["en"])
            raw_tags = [
                MoodOrchestrationEngine.normalize_mood(m)
                for m in (entry.get("mood_tags") or ["funny"])
            ]
            prim = MoodOrchestrationEngine.normalize_mood(
                entry.get("primary_mood") or (raw_tags[0] if raw_tags else "funny")
            )
            tmpl, _ = QuestionTemplate.objects.update_or_create(
                canonical_key=entry["canonical_key"],
                defaults={
                    "content_pack": entry.get("content_pack", "core_20k"),
                    "adult_category": entry.get("adult_category", ""),
                    "game_id": entry["game_id"],
                    "prompt_kind": entry["prompt_kind"],
                    "maturity_bucket": entry["maturity_bucket"],
                    "minimum_age": entry["minimum_age"],
                    "maximum_age_if_applicable": entry.get("maximum_age_if_applicable"),
                    "targeting_type": entry.get("targeting_type", "INDIVIDUAL"),
                    "min_eligible_pairs": entry.get("min_eligible_pairs", 0),
                    "allowed_relationships": entry.get("allowed_relationships", ["any"]),
                    "prohibited_relationships": entry.get("prohibited_relationships", []),
                    "physical_contact_type": entry.get("physical_contact_type", "none"),
                    "romantic_contact": entry.get("romantic_contact", False),
                    "requires_mutual_willingness": entry.get("requires_mutual_willingness", False),
                    "targeting_roles": entry.get("targeting_roles", "none"),
                    "group_size_min": entry.get("group_size_min", 2),
                    "group_size_max": entry.get("group_size_max", 20),
                    "primary_mood": prim,
                    "mood_tags": raw_tags,
                    "mood_weights": entry.get("mood_weights", {m: 1.0 for m in raw_tags}),
                    "surprise_eligible": entry.get("surprise_eligible", True),
                    "entertainment_style": entry.get("entertainment_style", "social_spark"),
                    "intensity": entry.get("intensity", 1),
                    "topic_tags": entry.get("topic_tags", []),
                    "device_modes": ["pass_the_phone", "multi_device", "tv_display"],
                    "placeholders": entry.get("placeholders", []),
                    "timer_hint_seconds": entry.get("timer_hint_seconds"),
                    "provenance": ProvenanceChoices.CURATED,
                    "review_status": entry.get("review_status", ReviewStatus.APPROVED),
                    "canonical_hash": c_hash,
                    "semantic_cluster_id": fingerprint,
                    "pack_version": "pilot-2",
                },
            )
            for loc_code in ("en",):
                QuestionLocalization.objects.update_or_create(
                    template=tmpl,
                    locale=loc_code,
                    version=1,
                    defaults={
                        "prompt_text": entry[loc_code],
                        "options_localized": entry.get(f"options_{loc_code}", []),
                        "review_status": entry.get("review_status", ReviewStatus.APPROVED),
                    },
                )
            prompts_seeded += 1
    return games_synced, prompts_seeded


class Command(BaseCommand):
    help = "Sync 12 GameDefinitions and seed curated English pilot prompts."

    def handle(self, *args, **options):
        games_synced, prompts_seeded = seed_pilot_database()
        self.stdout.write(
            self.style.SUCCESS(
                f"Synced {games_synced} games and seeded {prompts_seeded} curated pilot templates (English)."
            )
        )
