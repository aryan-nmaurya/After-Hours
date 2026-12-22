from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db.models import Sum

from apps.content.models import QuestionTemplate
from apps.intelligence.estimator import estimate_library_generation_cost
from apps.intelligence.gateway import GeminiGateway
from apps.intelligence.models import AIUsageLog, GenerationJob
from apps.intelligence.pipeline import run_generation_batch

PILOT_PLAN = [
    # Normal (core_20k) - 30 targets
    {"game_id": "truth_or_dare", "prompt_kind": "dare", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "reckless, chaotic, funny", "target": 10},
    {"game_id": "most_likely_to", "prompt_kind": "nomination", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "funny, wholesome, competitive", "target": 10},
    {"game_id": "would_you_rather", "prompt_kind": "dilemma", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "chaotic, nostalgic, icebreaker", "target": 10},
    # Teen (core_20k) - 30 targets
    {"game_id": "truth_or_dare", "prompt_kind": "truth", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "savage, awkward, mysterious", "target": 10},
    {"game_id": "never_have_i_ever", "prompt_kind": "statement", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "awkward, funny, deep", "target": 10},
    {"game_id": "hot_seat", "prompt_kind": "hot_seat", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "savage, competitive, deep", "target": 10},
    # Original Adult (core_20k) - 30 targets
    {"game_id": "truth_or_dare", "prompt_kind": "truth", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "bold_personal", "mood_hint": "spicy, deep, mysterious", "target": 10},
    {"game_id": "never_have_i_ever", "prompt_kind": "statement", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "romantic_flirting", "mood_hint": "romantic, spicy, awkward", "target": 10},
    {"game_id": "wrong_answers_only", "prompt_kind": "wrong_answer", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "funny_adult", "mood_hint": "funny, reckless, chaotic", "target": 10},
    # Adult Relationship Expansion (adult_relationship_5k) - 30 targets
    {"game_id": "truth_or_dare", "prompt_kind": "dare", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "romantic_dares_kissing", "mood_hint": "romantic, spicy, reckless", "target": 10},
    {"game_id": "most_likely_to", "prompt_kind": "nomination", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "multi_couple_challenges", "mood_hint": "romantic, savage, funny", "target": 10},
    {"game_id": "rapid_fire", "prompt_kind": "rapid", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "couple_vs_couple_competitions", "mood_hint": "competitive, romantic, chaotic", "target": 10},
]


class Command(BaseCommand):
    help = "Run a controlled 120-template representative Gemini generation pilot across all 4 content allocations."

    def add_arguments(self, parser):
        parser.add_argument("--batch-size", type=int, default=12)
        parser.add_argument("--clean-drafts", action="store_true")

    def handle(self, *args, **options):
        if not settings.GEMINI_API_KEY:
            self.stderr.write("GEMINI_API_KEY is missing. Aborting pilot.")
            return

        if options["clean_drafts"]:
            QuestionTemplate.objects.filter(provenance="gemini").delete()
            GenerationJob.objects.all().delete()

        cache.delete(GeminiGateway.CIRCUIT_KEY)
        cache.delete(GeminiGateway.FAIL_COUNT_KEY)

        batch_size = int(options["batch_size"])
        log_count_before = AIUsageLog.objects.count()
        t_start = time.monotonic()

        jobs: list[GenerationJob] = []
        for idx, spec in enumerate(PILOT_PLAN, start=1):
            cache.delete(GeminiGateway.CIRCUIT_KEY)
            job = GenerationJob.objects.create(
                game_id=spec["game_id"],
                prompt_kind=spec["prompt_kind"],
                maturity_bucket=spec["maturity_bucket"],
                content_pack=spec["content_pack"],
                adult_category=spec["adult_category"],
                target_count=spec["target"],
                batch_size=batch_size,
                cursor_state={"mood_hint": spec["mood_hint"]},
            )
            run_generation_batch(job)
            job.refresh_from_db()
            jobs.append(job)
            print(
                f"[{idx}/12] {spec['content_pack']} {spec['maturity_bucket']} {spec['game_id']}: "
                f"status={job.status} drafts={job.created_drafts_count} dupes={job.duplicate_count} rej={job.rejected_count}",
                flush=True,
            )

        elapsed_s = round(time.monotonic() - t_start, 2)
        new_logs = list(
            AIUsageLog.objects.order_by("-created_at")[
                : max(0, AIUsageLog.objects.count() - log_count_before)
            ]
        )
        log_ids = [x.id for x in new_logs]
        agg = AIUsageLog.objects.filter(id__in=log_ids).aggregate(
            prompt_tokens=Sum("prompt_tokens"),
            completion_tokens=Sum("completion_tokens"),
            total_tokens=Sum("total_tokens"),
            usd=Sum("estimated_cost_usd"),
        )
        model_usage = Counter(x.model_name for x in new_logs if x.success)
        model_failures = Counter(x.model_name for x in new_logs if not x.success)
        success_calls = sum(model_usage.values())
        failure_calls = sum(model_failures.values())

        created_total = sum(j.created_drafts_count for j in jobs)
        dupes_total = sum(j.duplicate_count for j in jobs)
        rejected_total = sum(j.rejected_count for j in jobs)
        attempted = created_total + dupes_total + rejected_total

        avg_prompt_per_call = (
            round(int(agg["prompt_tokens"] or 0) / max(1, success_calls), 1)
            if success_calls
            else 950
        )
        avg_out_per_item = (
            round(int(agg["completion_tokens"] or 0) / max(1, created_total), 1)
            if created_total
            else 280
        )
        measured_25k_est = estimate_library_generation_cost(
            model_name=settings.GEMINI_MODEL,
            batch_size=25,
            avg_prompt_tokens_per_batch=int(avg_prompt_per_call),
            avg_output_tokens_per_item=int(avg_out_per_item),
        )

        # Distribution across all generated pilot drafts
        drafts = list(
            QuestionTemplate.objects.filter(provenance="gemini", is_synthetic=False)
            .prefetch_related("localizations")
            .order_by("created_at", "id")
        )
        by_game = Counter(t.game_id for t in drafts)
        by_alloc = Counter(f"{t.content_pack}:{t.maturity_bucket}" for t in drafts)
        by_primary_mood = Counter(t.primary_mood for t in drafts)
        by_intensity = Counter(t.intensity for t in drafts)
        by_targeting = Counter(t.targeting_type for t in drafts)
        by_contact = Counter(t.physical_contact_type for t in drafts)
        by_rel = Counter(",".join(sorted(t.allowed_relationships or ["any"])) for t in drafts)

        # Export JSONL artifact
        call_command("export_generated_jsonl", output="../docs/generated_pilot_export.jsonl")

        metrics = {
            "primary_model": settings.GEMINI_MODEL,
            "fallback_model": getattr(settings, "GEMINI_FALLBACK_MODEL", ""),
            "model_success_calls": dict(model_usage),
            "model_failed_calls": dict(model_failures),
            "api_calls_total": len(new_logs),
            "api_failures": failure_calls,
            "api_failure_rate_pct": round((failure_calls / max(1, len(new_logs))) * 100, 2),
            "elapsed_seconds": elapsed_s,
            "templates_per_minute": round((created_total / max(0.1, elapsed_s)) * 60, 1),
            "jobs_completed": sum(1 for j in jobs if j.status == "completed"),
            "jobs_failed": sum(1 for j in jobs if j.status != "completed"),
            "drafts_created": created_total,
            "approved_created": QuestionTemplate.objects.filter(
                provenance="gemini", review_status="approved"
            ).count(),
            "localizations_created": sum(t.localizations.count() for t in drafts),
            "duplicates_rejected": dupes_total,
            "moderation_rejected": rejected_total,
            "duplicate_rate_pct": round((dupes_total / max(1, attempted)) * 100, 2),
            "moderation_rejection_rate_pct": round((rejected_total / max(1, attempted)) * 100, 2),
            "prompt_tokens": int(agg["prompt_tokens"] or 0),
            "completion_tokens": int(agg["completion_tokens"] or 0),
            "total_tokens": int(agg["total_tokens"] or 0),
            "actual_pilot_cost_usd": round(float(agg["usd"] or 0.0), 6),
            "indicative_full_25k_projection_from_pilot": measured_25k_est,
            "distributions": {
                "by_allocation": dict(by_alloc),
                "by_game": dict(by_game),
                "by_primary_mood": dict(by_primary_mood),
                "by_intensity": dict(sorted(by_intensity.items())),
                "by_targeting": dict(by_targeting),
                "by_contact": dict(by_contact),
                "by_allowed_relationships": dict(by_rel),
            },
            "rejection_reasons": [r for j in jobs for r in (j.rejection_log or [])],
            "job_errors": [j.last_error for j in jobs if j.last_error],
        }
        Path("../docs/pilot_metrics.json").write_text(
            json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        self.stdout.write(json.dumps(metrics, indent=2, ensure_ascii=False))
