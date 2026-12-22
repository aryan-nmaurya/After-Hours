from __future__ import annotations

import json
import statistics
import time
from collections import Counter
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Sum

from apps.content.models import LifecycleState, QuestionTemplate, ReviewStatus
from apps.intelligence.critic_pipeline import ContentIntelligencePipeline
from apps.intelligence.estimator import estimate_library_generation_cost
from apps.intelligence.gateway import GeminiGateway
from apps.intelligence.models import AIUsageLog, ContentQualityEvaluation, GenerationJob
from apps.intelligence.schemas import IndependentCriticBatch

PILOT_V2_PLAN = [
    # Core Normal (60 items across 6 games)
    {"game_id": "truth_or_dare", "prompt_kind": "dare", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "reckless, chaotic, funny", "target": 12},
    {"game_id": "most_likely_to", "prompt_kind": "nomination", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "funny, wholesome, competitive", "target": 12},
    {"game_id": "would_you_rather", "prompt_kind": "dilemma", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "chaotic, mysterious, nostalgic", "target": 10},
    {"game_id": "this_or_that", "prompt_kind": "binary", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "funny, icebreaker, competitive", "target": 10},
    {"game_id": "friendship_test", "prompt_kind": "preference", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "wholesome, funny, awkward", "target": 8},
    {"game_id": "two_truths_and_a_lie", "prompt_kind": "theme", "maturity_bucket": "normal", "content_pack": "core_20k", "adult_category": "", "mood_hint": "mysterious, nostalgic, icebreaker", "target": 8},

    # Core Teen (80 items across 6 games, prioritizing reckless/savage/chaotic/funny/mysterious)
    {"game_id": "truth_or_dare", "prompt_kind": "truth", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "savage, reckless, mysterious", "target": 15},
    {"game_id": "never_have_i_ever", "prompt_kind": "statement", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "awkward, reckless, funny", "target": 15},
    {"game_id": "hot_seat", "prompt_kind": "hot_seat", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "savage, deep, mysterious", "target": 14},
    {"game_id": "five_second_rule", "prompt_kind": "five_second", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "chaotic, funny, competitive", "target": 12},
    {"game_id": "wrong_answers_only", "prompt_kind": "wrong_answer", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "funny, chaotic, savage", "target": 12},
    {"game_id": "finish_the_sentence", "prompt_kind": "sentence", "maturity_bucket": "teen", "content_pack": "core_20k", "adult_category": "", "mood_hint": "chaotic, savage, nostalgic", "target": 12},

    # Core Adult 8K (80 items across 5 games)
    {"game_id": "truth_or_dare", "prompt_kind": "truth", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "bold_personal", "mood_hint": "spicy, deep, mysterious", "target": 18},
    {"game_id": "never_have_i_ever", "prompt_kind": "statement", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "romantic_flirting", "mood_hint": "spicy, romantic, awkward", "target": 16},
    {"game_id": "wrong_answers_only", "prompt_kind": "wrong_answer", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "funny_adult", "mood_hint": "funny, reckless, savage", "target": 16},
    {"game_id": "rapid_fire", "prompt_kind": "rapid", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "dating_experiences", "mood_hint": "reckless, competitive, chaotic", "target": 15},
    {"game_id": "hot_seat", "prompt_kind": "hot_seat", "maturity_bucket": "adult", "content_pack": "core_20k", "adult_category": "awkward_confessions", "mood_hint": "savage, awkward, deep", "target": 15},

    # Adult Relationship Expansion 5K (80 items across all targeting modes)
    {"game_id": "truth_or_dare", "prompt_kind": "dare", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "romantic_dares_kissing", "mood_hint": "romantic, spicy, reckless", "target": 16},
    {"game_id": "most_likely_to", "prompt_kind": "nomination", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "multi_couple_challenges", "mood_hint": "romantic, savage, funny", "target": 16},
    {"game_id": "rapid_fire", "prompt_kind": "rapid", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "couple_vs_couple_competitions", "mood_hint": "competitive, chaotic, romantic", "target": 16},
    {"game_id": "would_you_rather", "prompt_kind": "dilemma", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "bold_relationship_questions", "mood_hint": "spicy, romantic, deep", "target": 16},
    {"game_id": "finish_the_sentence", "prompt_kind": "sentence", "maturity_bucket": "adult", "content_pack": "adult_relationship_5k", "adult_category": "relationship_compatibility", "mood_hint": "romantic, funny, awkward", "target": 16},
]


class Command(BaseCommand):
    help = "Re-evaluate Pilot V1 120 drafts and execute the 300-template Pilot V2 + model comparison benchmark."

    def add_arguments(self, parser):
        parser.add_argument("--skip-v1-reeval", action="store_true")
        parser.add_argument("--clean-v2", action="store_true")
        parser.add_argument("--compare-models", action="store_true")

    def handle(self, *args, **options):
        if not settings.GEMINI_STATIC_GENERATION_ENABLED:
            raise CommandError("Legacy paid generation is disabled. Use English native-agent draft imports.")
        if not settings.GEMINI_API_KEY:
            self.stderr.write("GEMINI_API_KEY missing.")
            return

        if options["clean_v2"]:
            QuestionTemplate.objects.filter(pack_version="pilot-v2").delete()

        cache.delete(GeminiGateway.CIRCUIT_KEY)
        cache.delete(GeminiGateway.FAIL_COUNT_KEY)

        pipe = ContentIntelligencePipeline()

        # Phase 1: Re-evaluate existing 120 Pilot V1 items with strict calibrated rubric
        if not options["skip_v1_reeval"]:
            v1_qs = QuestionTemplate.objects.filter(
                provenance="gemini", pack_version="gemini-draft"
            )
            print(f"Re-evaluating {v1_qs.count()} Pilot V1 items with calibrated 15-dim + adversarial rubric...", flush=True)
            v1_stats = pipe.reevaluate_existing_templates(v1_qs, batch_size=12)
            print("V1 Re-evaluation result:", v1_stats, flush=True)
        else:
            v1_evals = list(ContentQualityEvaluation.objects.filter(template__pack_version="gemini-draft"))
            v1_stats = {
                "evaluated": len(v1_evals),
                "human_review_pending": sum(1 for e in v1_evals if e.passed_all_gates),
                "rejected": sum(1 for e in v1_evals if not e.passed_all_gates),
                "avg_overall_score": round(statistics.mean([e.overall_score for e in v1_evals]), 2) if v1_evals else 0.0,
                "min_dimension_floor": min([e.min_dimension_score for e in v1_evals]) if v1_evals else 0.0,
            }
            print("Loaded existing V1 Re-evaluation summary:", v1_stats, flush=True)

        # Phase 2: Optional quick model comparison (gemini-3.1-flash-lite vs gemini-3.5-flash-lite evaluator)
        model_cmp = {}
        if options["compare_models"]:
            sample_qs = list(QuestionTemplate.objects.filter(provenance="gemini").prefetch_related("localizations")[:5])
            sample_dicts = []
            for t in sample_qs:
                locs = {
                    loc.locale: loc.prompt_text
                    for loc in t.localizations.all()
                    if not loc.is_archived and loc.locale in ("en", "hinglish")
                }
                sample_dicts.append({
                    "en": locs.get("en", ""),
                    "hinglish": locs.get("hinglish", ""),
                    "primary_mood": t.primary_mood,
                    "targeting_type": t.targeting_type,
                    "allowed_relationships": t.allowed_relationships,
                    "physical_contact_type": t.physical_contact_type,
                })
            if sample_dicts:
                for m_name in ("gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3-flash-preview"):
                    t0 = time.monotonic()
                    try:
                        res = GeminiGateway(model_name=m_name)._call_structured(
                            primary_model=m_name,
                            instruction=(
                                "Score each of these 5 party prompts strictly from 1..10 across all 15 dimensions:\n"
                                + "\n".join(f"[{i}] {x['en']}" for i, x in enumerate(sample_dicts))
                            ),
                            response_schema=IndependentCriticBatch,
                            est_prompt=800,
                            est_cand=700,
                            temperature=0.2,
                            bypass_circuit=True,
                        )
                        scores = [e.entertainment_value for e in res.evaluations]
                        model_cmp[m_name] = {
                            "status": "ok",
                            "latency_s": round(time.monotonic() - t0, 2),
                            "entertainment_scores": scores,
                            "avg": round(sum(scores) / max(1, len(scores)), 2),
                        }
                    except Exception as exc:
                        model_cmp[m_name] = {"status": "failed", "error": str(exc)[:140]}
            print("Model comparison:", model_cmp, flush=True)

        # Phase 3: Run 300-template Pilot V2 across all 12 games, 13 moods, 4 allocations
        log_before = AIUsageLog.objects.count()
        t_v2_start = time.monotonic()
        agg_summary = {"human_review_pending": 0, "rejected": 0, "duplicates": 0, "revised": 0}

        for idx, spec in enumerate(PILOT_V2_PLAN, start=1):
            cache.delete(GeminiGateway.CIRCUIT_KEY)
            job = GenerationJob.objects.create(
                game_id=spec["game_id"],
                prompt_kind=spec["prompt_kind"],
                maturity_bucket=spec["maturity_bucket"],
                content_pack=spec["content_pack"],
                adult_category=spec["adult_category"],
                target_count=spec["target"],
                batch_size=spec["target"],
                cursor_state={"mood_hint": spec["mood_hint"]},
            )
            res = pipe.run_quality_job(job)
            for k in agg_summary:
                agg_summary[k] += res.get(k, 0)
            print(
                f"[V2 {idx}/{len(PILOT_V2_PLAN)}] {spec['content_pack']} {spec['maturity_bucket']} {spec['game_id']} -> "
                f"pending_review={res['human_review_pending']} rev={res['revised']} rej={res['rejected']} dup={res['duplicates']}",
                flush=True,
            )

        elapsed_v2 = round(time.monotonic() - t_v2_start, 2)
        new_logs = list(
            AIUsageLog.objects.order_by("-created_at")[: max(0, AIUsageLog.objects.count() - log_before)]
        )
        log_ids = [x.id for x in new_logs]
        tok_agg = AIUsageLog.objects.filter(id__in=log_ids).aggregate(
            prompt_tokens=Sum("prompt_tokens"),
            completion_tokens=Sum("completion_tokens"),
            total_tokens=Sum("total_tokens"),
            usd=Sum("estimated_cost_usd"),
        )

        # Gather Pilot V2 records (pack_version='pilot-v2')
        v2_qs = QuestionTemplate.objects.filter(pack_version="pilot-v2").prefetch_related(
            "localizations", "quality_evaluations"
        )
        v2_list = list(v2_qs.order_by("created_at", "id"))
        v2_pending = [t for t in v2_list if t.lifecycle_state == LifecycleState.HUMAN_REVIEW_PENDING]

        # Score distributions across ALL evaluated V2 items and passed V2 items
        all_evals = list(ContentQualityEvaluation.objects.filter(template__pack_version="pilot-v2"))
        overall_scores = [e.overall_score for e in all_evals]
        min_dim_scores = [e.min_dimension_score for e in all_evals]
        passed_evals = [e for e in all_evals if e.passed_all_gates]

        dist = {
            "total_candidates_saved": len(v2_list),
            "human_review_pending": len(v2_pending),
            "rejected_candidates": len(v2_list) - len(v2_pending),
            "auto_approved": v2_qs.filter(review_status=ReviewStatus.APPROVED).count(),
            "overall_score_min": min(overall_scores) if overall_scores else 0,
            "overall_score_max": max(overall_scores) if overall_scores else 0,
            "overall_score_median": round(statistics.median(overall_scores), 2) if overall_scores else 0,
            "overall_score_mean": round(statistics.mean(overall_scores), 2) if overall_scores else 0,
            "min_dimension_floor": min(min_dim_scores) if min_dim_scores else 0,
            "passed_overall_mean": round(statistics.mean([e.overall_score for e in passed_evals]), 2) if passed_evals else 0,
            "by_allocation": dict(Counter(f"{t.content_pack}:{t.maturity_bucket}" for t in v2_pending)),
            "by_game": dict(Counter(t.game_id for t in v2_pending)),
            "by_primary_mood": dict(Counter(t.primary_mood for t in v2_pending)),
            "by_targeting": dict(Counter(t.targeting_type for t in v2_pending)),
            "by_intensity": dict(sorted(Counter(t.intensity for t in v2_pending).items())),
        }

        # Export full Pilot V2 JSONL with evaluation metadata & lifecycle status
        out_jsonl = Path("../docs/generated_pilot_v2_export.jsonl")
        with out_jsonl.open("w", encoding="utf-8") as fh:
            for tmpl in v2_list:
                locs = {loc.locale: loc for loc in tmpl.localizations.all()}
                ev = tmpl.quality_evaluations.order_by("-created_at").first()
                rec = {
                    "id": str(tmpl.id),
                    "canonical_key": tmpl.canonical_key,
                    "content_pack": tmpl.content_pack,
                    "adult_category": tmpl.adult_category,
                    "game_id": tmpl.game_id,
                    "prompt_kind": tmpl.prompt_kind,
                    "maturity_bucket": tmpl.maturity_bucket,
                    "targeting_type": tmpl.targeting_type,
                    "primary_mood": tmpl.primary_mood,
                    "mood_tags": tmpl.mood_tags,
                    "concept_family": tmpl.concept_family,
                    "opening_pattern": tmpl.opening_pattern,
                    "intensity": tmpl.intensity,
                    "allowed_relationships": tmpl.allowed_relationships,
                    "physical_contact_type": tmpl.physical_contact_type,
                    "lifecycle_state": tmpl.lifecycle_state,
                    "review_status": tmpl.review_status,
                    "quality_score": tmpl.quality_score,
                    "evaluation": {
                        "rubric_version": ev.rubric_version if ev else "v2",
                        "evaluator_model": ev.evaluator_model if ev else "",
                        "min_dimension_score": ev.min_dimension_score if ev else 0,
                        "overall_score": ev.overall_score if ev else 0,
                        "dimension_scores": ev.dimension_scores if ev else {},
                        "adversarial_verdict": ev.adversarial_verdict if ev else "",
                        "adversarial_flags": ev.adversarial_flags if ev else [],
                        "localization_scores": ev.localization_scores if ev else {},
                        "revision_count": ev.revision_count if ev else 0,
                        "passed_all_gates": ev.passed_all_gates if ev else False,
                    },
                    "localizations": {
                        lc: {
                            "prompt_text": locs[lc].prompt_text,
                            "options_localized": locs[lc].options_localized,
                        }
                        for lc in ("en", "hinglish")
                        if lc in locs and not locs[lc].is_archived
                    },
                }
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

        report = {
            "v1_reevaluation": v1_stats,
            "model_comparison": model_cmp,
            "v2_summary": agg_summary,
            "v2_elapsed_seconds": elapsed_v2,
            "v2_tokens": {
                "prompt_tokens": int(tok_agg["prompt_tokens"] or 0),
                "completion_tokens": int(tok_agg["completion_tokens"] or 0),
                "total_tokens": int(tok_agg["total_tokens"] or 0),
                "actual_usd": round(float(tok_agg["usd"] or 0.0), 6),
            },
            "v2_distributions": dist,
            "full_25k_qa_cost_projection": estimate_library_generation_cost(
                model_name=settings.GEMINI_MODEL,
                evaluator_model=settings.GEMINI_EVALUATOR_MODEL,
                include_full_qa_stages=True,
            ),
        }
        Path("../docs/pilot_v2_metrics.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        self.stdout.write(json.dumps(report, indent=2, ensure_ascii=False))
