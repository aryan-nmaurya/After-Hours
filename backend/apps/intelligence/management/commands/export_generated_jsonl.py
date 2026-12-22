from __future__ import annotations

import json
from pathlib import Path

from django.core.management.base import BaseCommand

from apps.content.models import QuestionTemplate


class Command(BaseCommand):
    help = "Export generated QuestionTemplate records and English prompts to JSONL."

    def add_arguments(self, parser):
        parser.add_argument("--output", default="../docs/generated_pilot_export.jsonl")
        parser.add_argument("--provenance", default="gemini")
        parser.add_argument("--review-status", default=None)

    def handle(self, *args, **options):
        qs = (
            QuestionTemplate.objects.filter(
                is_synthetic=False,
                provenance=options["provenance"],
            )
            .prefetch_related("localizations")
            .order_by("created_at", "id")
        )
        if options["review_status"]:
            qs = qs.filter(review_status=options["review_status"])

        out_path = Path(options["output"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with out_path.open("w", encoding="utf-8") as fh:
            for tmpl in qs:
                locs = {loc.locale: loc for loc in tmpl.localizations.all()}
                record = {
                    "id": str(tmpl.id),
                    "canonical_key": tmpl.canonical_key,
                    "content_pack": tmpl.content_pack,
                    "adult_category": tmpl.adult_category,
                    "game_id": tmpl.game_id,
                    "prompt_kind": tmpl.prompt_kind,
                    "maturity_bucket": tmpl.maturity_bucket,
                    "minimum_age": tmpl.minimum_age,
                    "targeting_type": tmpl.targeting_type,
                    "allowed_relationships": tmpl.allowed_relationships,
                    "prohibited_relationships": tmpl.prohibited_relationships,
                    "physical_contact_type": tmpl.physical_contact_type,
                    "romantic_contact": tmpl.romantic_contact,
                    "requires_mutual_willingness": tmpl.requires_mutual_willingness,
                    "primary_mood": tmpl.primary_mood,
                    "mood_tags": tmpl.mood_tags,
                    "intensity": tmpl.intensity,
                    "review_status": tmpl.review_status,
                    "canonical_hash": tmpl.canonical_hash,
                    "semantic_cluster_id": tmpl.semantic_cluster_id,
                    "localizations": {
                        locale: {
                            "prompt_text": locs[locale].prompt_text,
                            "options_localized": locs[locale].options_localized,
                            "review_status": locs[locale].review_status,
                        }
                        for locale in ("en",)
                        if locale in locs and not locs[locale].is_archived
                    },
                }
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1

        self.stdout.write(f"Exported {count} templates to {out_path}")
