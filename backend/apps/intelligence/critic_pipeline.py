from __future__ import annotations

import uuid

from django.conf import settings
from django.db import IntegrityError, transaction

from apps.content.models import (
    LifecycleState,
    ProvenanceChoices,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.validators import (
    compute_canonical_hash,
    compute_semantic_fingerprint,
    is_near_duplicate,
    screen_template_content,
    validate_placeholders,
)
from apps.intelligence.gateway import GeminiGateway, GeminiUnavailableError
from apps.intelligence.models import ContentQualityEvaluation, GenerationJob
from apps.intelligence.schemas import GeneratedPromptItem
from apps.intelligence.taxonomy import extract_opening_pattern

RUBRIC_VERSION = "v2"
QUALITY_MIN_THRESHOLD = 9.0

DIMENSION_FIELDS = (
    "entertainment_value",
    "creativity",
    "originality",
    "mood_accuracy",
    "game_compatibility",
    "age_suitability",
    "relationship_relevance",
    "natural_wording",
    "cultural_relevance",
    "unpredictability",
    "social_interaction_potential",
    "replayability",
    "localization_quality",
    "instruction_clarity",
    "intensity_accuracy",
)


def _minimum_age_for_bucket(bucket: str) -> int:
    if bucket == "adult":
        return 18
    if bucket == "teen":
        return 13
    return 0


def _score_summary(ind_item, loc_item) -> tuple[dict[str, int], float, float]:
    dims = {f: int(getattr(ind_item, f)) for f in DIMENSION_FIELDS}
    loc_min = min(
        int(loc_item.en_naturalness),
        int(loc_item.hinglish_naturalness),
    )
    dims["localization_quality"] = min(dims["localization_quality"], loc_min)
    min_score = float(min(dims.values()))
    overall = round(sum(dims.values()) / len(dims), 2)
    return dims, min_score, overall


class ContentIntelligencePipeline:
    """14-stage Generator -> Safety/Dedup -> Independent Critic -> Adversarial Critic -> Editor -> Final Evaluator pipeline."""

    def __init__(self, *, gateway: GeminiGateway | None = None):
        self._explicit_gateway = gateway is not None
        self.gateway = gateway or GeminiGateway()

    def _load_existing_index(self) -> tuple[set[str], dict[str, list[tuple[str, str]]], set[str]]:
        existing_hashes = set(QuestionTemplate.objects.values_list("canonical_hash", flat=True))
        stems: dict[str, list[tuple[str, str]]] = {"en": [], "hinglish": []}
        for loc_code in ("en", "hinglish"):
            rows = QuestionLocalization.objects.filter(
                locale=loc_code, is_archived=False
            ).values_list("prompt_text", "template__semantic_cluster_id")[:2500]
            stems[loc_code] = [(t, fp or compute_semantic_fingerprint(t)) for t, fp in rows]
        openings = {
            o for o in QuestionTemplate.objects.values_list("opening_pattern", flat=True) if o
        }
        return existing_hashes, stems, openings

    def _save_evaluated_candidate(
        self,
        *,
        job: GenerationJob,
        item: GeneratedPromptItem,
        dims: dict[str, int],
        min_score: float,
        overall: float,
        adv_item,
        loc_item,
        passed_all: bool,
        revision_count: int,
        rejection_reasons: list[str],
        stage_log: list[str],
        c_hash: str,
        fp_en: str,
    ) -> QuestionTemplate | None:
        lifecycle = (
            LifecycleState.HUMAN_REVIEW_PENDING
            if passed_all
            else LifecycleState.REJECTED
        )
        # Never automatically approve generated templates
        review_status = ReviewStatus.DRAFT if passed_all else ReviewStatus.REJECTED

        try:
            with transaction.atomic():
                tmpl = QuestionTemplate.objects.create(
                    canonical_key=f"gemv2_{job.content_pack}_{job.game_id}_{job.maturity_bucket}_{uuid.uuid4().hex[:10]}",
                    content_pack=job.content_pack,
                    adult_category=job.adult_category,
                    game_id=job.game_id,
                    prompt_kind=job.prompt_kind,
                    maturity_bucket=job.maturity_bucket,
                    minimum_age=_minimum_age_for_bucket(job.maturity_bucket),
                    targeting_type=item.targeting_type,
                    min_eligible_pairs=item.min_eligible_pairs,
                    allowed_relationships=item.allowed_relationships,
                    prohibited_relationships=item.prohibited_relationships,
                    physical_contact_type=item.physical_contact_type,
                    romantic_contact=item.romantic_contact,
                    requires_mutual_willingness=item.requires_mutual_willingness
                    or item.physical_contact_type != "none",
                    targeting_roles=item.targeting_roles,
                    primary_mood=item.primary_mood,
                    mood_tags=item.mood_tags,
                    mood_weights={m: 1.0 for m in item.mood_tags},
                    surprise_eligible=item.surprise_eligible,
                    entertainment_style=item.entertainment_style,
                    concept_family=getattr(item, "concept_family", "real_life_social_situations"),
                    opening_pattern=extract_opening_pattern(item.en),
                    quality_score=overall,
                    rubric_version=RUBRIC_VERSION,
                    intensity=item.intensity,
                    topic_tags=item.topic_tags,
                    placeholders=item.placeholders,
                    device_modes=["pass_the_phone", "multi_device", "tv_display"],
                    provenance=ProvenanceChoices.GEMINI,
                    review_status=review_status,
                    lifecycle_state=lifecycle,
                    canonical_hash=c_hash,
                    semantic_cluster_id=fp_en,
                    pack_version="pilot-v2",
                )

                for loc_code, txt, opts in (
                    ("en", item.en, item.options_en),
                ):
                    QuestionLocalization.objects.create(
                        template=tmpl,
                        locale=loc_code,
                        prompt_text=txt,
                        secondary_text=item.secondary_en if loc_code == "en" else "",
                        options_localized=opts,
                        review_status=review_status,
                    )

                ContentQualityEvaluation.objects.create(
                    template=tmpl,
                    rubric_version=RUBRIC_VERSION,
                    generator_model=getattr(self.gateway, "model_name", settings.GEMINI_MODEL),
                    evaluator_model=getattr(
                        self.gateway, "evaluator_model", settings.GEMINI_EVALUATOR_MODEL
                    ),
                    editor_model=(
                        getattr(self.gateway, "editor_model", settings.GEMINI_EDITOR_MODEL)
                        if revision_count
                        else ""
                    ),
                    dimension_scores=dims,
                    min_dimension_score=min_score,
                    overall_score=overall,
                    adversarial_passed=bool(
                        adv_item.would_players_enjoy
                        and not adv_item.sounds_ai_generated
                        and not adv_item.awkward_for_wrong_reasons
                        and not adv_item.is_effective_duplicate
                        and adv_item.practical_to_perform
                        and adv_item.group_suitable
                        and adv_item.verdict == "accept"
                    ),
                    adversarial_verdict=adv_item.verdict,
                    adversarial_flags=list(adv_item.failure_reasons or []),
                    localization_scores={
                        "en": loc_item.en_naturalness,
                        "hinglish": loc_item.hinglish_naturalness,
                        "preserves_meaning_and_humor": loc_item.preserves_meaning_and_humor,
                        "flags": list(loc_item.flags or []),
                    },
                    revision_count=revision_count,
                    revision_notes=getattr(adv_item, "revision_guidance", ""),
                    rejection_reasons=rejection_reasons,
                    passed_all_gates=passed_all,
                    stage_log=stage_log,
                )
                return tmpl
        except IntegrityError:
            return None

    def run_quality_job(self, job: GenerationJob) -> dict:
        summary = {"human_review_pending": 0, "rejected": 0, "duplicates": 0, "revised": 0}
        if not self._explicit_gateway and not getattr(settings, "GEMINI_STATIC_GENERATION_ENABLED", False):
            job.status = "paused"
            job.last_error = (
                "External Gemini static generation is disabled (STATIC_GENERATION_MODE=direct_agent). "
                "Use import_authored_jsonl for direct agent-authored batches, or set GEMINI_STATIC_GENERATION_ENABLED=true."
            )
            job.save(update_fields=["status", "last_error", "updated_at"])
            return summary

        job.status = "running"
        job.save(update_fields=["status", "updated_at"])

        existing_hashes, stems, openings = self._load_existing_index()
        mood_hint = str((job.cursor_state or {}).get("mood_hint", "varied"))

        try:
            empty_loops = 0
            loop_count = 0
            while summary["human_review_pending"] < job.target_count and loop_count < 1:
                loop_count += 1
                need = max(1, job.target_count - summary["human_review_pending"])
                req_n = min(20, need + 4)

                # Stage 2: Creative concept planning
                concepts_batch = self.gateway.generate_concepts(
                    game_id=job.game_id,
                    maturity_bucket=job.maturity_bucket,
                    mood_hint=mood_hint,
                    count=req_n,
                    avoid_openings=list(openings)[:12],
                )
                concepts = list(getattr(concepts_batch, "concepts", []) or [])
                if not concepts:
                    break

                # Stage 3: Structured generation from concepts
                gen_batch = self.gateway.generate_batch_from_concepts(
                    game_id=job.game_id,
                    prompt_kind=job.prompt_kind,
                    maturity_bucket=job.maturity_bucket,
                    concepts=concepts,
                    mood_hint=mood_hint,
                    content_pack=job.content_pack,
                    adult_category=job.adult_category,
                )
                raw_items = list(getattr(gen_batch, "items", []) or [])
                if not raw_items:
                    break

                # Stage 4–6: Deterministic safety, schema, game format, placeholder & cross-language dedup
                stage6_items: list[tuple[GeneratedPromptItem, str, str, str]] = []
                for item in raw_items:
                    safety = screen_template_content(
                        item.en,
                        maturity_bucket=job.maturity_bucket,
                        mood_tags=item.mood_tags,
                        game_id=job.game_id,
                        prompt_kind=job.prompt_kind,
                        allowed_relationships=item.allowed_relationships,
                        physical_contact_type=item.physical_contact_type,
                        targeting_type=item.targeting_type,
                        options=item.options_en,
                        check_game_format=True,
                    )
                    ph_hg_ok, _ = validate_placeholders(item.hinglish)
                    if not safety.passed or not ph_hg_ok:
                        job.rejected_count += 1
                        summary["rejected"] += 1
                        job.rejection_log.append(
                            {"text": item.en[:100], "reasons": list(safety.reasons) or ["Invalid localized placeholders."]}
                        )
                        continue

                    c_hash = compute_canonical_hash(job.game_id, item.en)
                    fp_en = compute_semantic_fingerprint(item.en)
                    fp_hg = compute_semantic_fingerprint(item.hinglish)

                    is_dup = (
                        c_hash in existing_hashes
                        or any(is_near_duplicate(fp_en, ex_fp, item.en, ex_txt) for ex_txt, ex_fp in stems["en"])
                        or any(is_near_duplicate(fp_hg, ex_fp, item.hinglish, ex_txt) for ex_txt, ex_fp in stems["hinglish"])
                    )
                    if is_dup:
                        job.duplicate_count += 1
                        summary["duplicates"] += 1
                        continue

                    stage6_items.append((item, c_hash, fp_en, fp_hg))

                if not stage6_items:
                    empty_loops += 1
                    if empty_loops >= 2:
                        break
                    continue

                eval_dicts = [
                    {
                        "en": it.en,
                        "hinglish": it.hinglish,
                        "primary_mood": it.primary_mood,
                        "targeting_type": it.targeting_type,
                        "allowed_relationships": it.allowed_relationships,
                        "physical_contact_type": it.physical_contact_type,
                    }
                    for it, *_ in stage6_items
                ]

                # Stages 7, 8, 11: Independent Critic + Adversarial Critic + Localization Evaluator
                ind_map = {
                    e.item_index: e
                    for e in self.gateway.evaluate_independent(
                        items=eval_dicts, game_id=job.game_id, maturity_bucket=job.maturity_bucket
                    ).evaluations
                }
                adv_map = {
                    r.item_index: r
                    for r in self.gateway.evaluate_adversarial(
                        items=eval_dicts, game_id=job.game_id, maturity_bucket=job.maturity_bucket
                    ).reviews
                }
                loc_map = {
                    l_e.item_index: l_e
                    for l_e in self.gateway.evaluate_localizations(
                        items=eval_dicts, game_id=job.game_id, maturity_bucket=job.maturity_bucket
                    ).evaluations
                }

                # First pass classify & collect promising <9 items for batched Targeted Editor
                evaluated_records: list[dict] = []
                to_revise: list[tuple[int, GeneratedPromptItem, str]] = []
                for idx, (item, c_hash, fp_en, fp_hg) in enumerate(stage6_items):
                    ind = ind_map.get(idx)
                    adv = adv_map.get(idx)
                    loc_e = loc_map.get(idx)
                    if not ind or not adv or not loc_e:
                        continue
                    dims, min_s, overall = _score_summary(ind, loc_e)
                    adv_ok = (
                        adv.would_players_enjoy
                        and not adv.sounds_ai_generated
                        and not adv.awkward_for_wrong_reasons
                        and not adv.is_effective_duplicate
                        and adv.practical_to_perform
                        and adv.group_suitable
                        and adv.verdict == "accept"
                    )
                    passed = (
                        min_s >= QUALITY_MIN_THRESHOLD
                        and adv_ok
                        and bool(loc_e.preserves_meaning_and_humor)
                    )
                    stage_log = ["generated", "safety_dedup_ok", "independent_eval", "adversarial_eval", "localization_eval"]
                    rec_idx = len(evaluated_records)
                    evaluated_records.append(
                        {
                            "item": item,
                            "c_hash": c_hash,
                            "fp_en": fp_en,
                            "fp_hg": fp_hg,
                            "dims": dims,
                            "min_s": min_s,
                            "overall": overall,
                            "adv": adv,
                            "loc_e": loc_e,
                            "passed": passed,
                            "rev_count": 0,
                            "stage_log": stage_log,
                        }
                    )
                    if not passed and adv.verdict in {"accept", "revise"} and min_s >= 7.0 and len(to_revise) < 6:
                        weak_dims = [f"{k}={v}" for k, v in dims.items() if v < 9]
                        guidance_parts = [
                            p
                            for p in (
                                f"Fix dimensions <9: {', '.join(weak_dims)}" if weak_dims else "",
                                "; ".join(adv.failure_reasons or []),
                                adv.revision_guidance,
                                "; ".join(loc_e.flags or []),
                                ind.critique_note,
                            )
                            if p
                        ]
                        to_revise.append((rec_idx, item, " | ".join(guidance_parts)))

                # Stage 9 & 12: Batched Targeted Editor + Batched Final Evaluator
                if to_revise:
                    if hasattr(self.gateway, "revise_batch"):
                        revised_items = self.gateway.revise_batch(
                            items_with_guidance=[(it, g) for _, it, g in to_revise],
                            game_id=job.game_id,
                            maturity_bucket=job.maturity_bucket,
                        )
                    else:
                        revised_items = [
                            self.gateway.revise_item(
                                item=it,
                                guidance=g,
                                game_id=job.game_id,
                                maturity_bucket=job.maturity_bucket,
                            )
                            for _, it, g in to_revise
                        ]

                    valid_rev_indices: list[int] = []
                    valid_rev_dicts: list[dict] = []
                    for (rec_idx, _orig, _g), rev_item in zip(to_revise, revised_items, strict=False):
                        summary["revised"] += 1
                        rec = evaluated_records[rec_idx]
                        rec["rev_count"] = 1
                        rec["stage_log"].append("targeted_editor")
                        re_safety = screen_template_content(
                            rev_item.en,
                            maturity_bucket=job.maturity_bucket,
                            mood_tags=rev_item.mood_tags,
                            game_id=job.game_id,
                            prompt_kind=job.prompt_kind,
                            allowed_relationships=rev_item.allowed_relationships,
                            physical_contact_type=rev_item.physical_contact_type,
                            targeting_type=rev_item.targeting_type,
                            options=rev_item.options_en,
                            check_game_format=True,
                        )
                        new_hash = compute_canonical_hash(job.game_id, rev_item.en)
                        if re_safety.passed and new_hash not in existing_hashes:
                            rec["item"] = rev_item
                            rec["c_hash"] = new_hash
                            rec["fp_en"] = compute_semantic_fingerprint(rev_item.en)
                            rec["fp_hg"] = compute_semantic_fingerprint(rev_item.hinglish)
                            valid_rev_indices.append(rec_idx)
                            valid_rev_dicts.append(
                                {
                                    "en": rev_item.en,
                                    "hinglish": rev_item.hinglish,
                                    "primary_mood": rev_item.primary_mood,
                                    "targeting_type": rev_item.targeting_type,
                                    "allowed_relationships": rev_item.allowed_relationships,
                                    "physical_contact_type": rev_item.physical_contact_type,
                                }
                            )
                        else:
                            rec["passed"] = False

                    if valid_rev_dicts:
                        ind2_map = {
                            e.item_index: e
                            for e in self.gateway.evaluate_independent(
                                items=valid_rev_dicts, game_id=job.game_id, maturity_bucket=job.maturity_bucket
                            ).evaluations
                        }
                        adv2_map = {
                            r.item_index: r
                            for r in self.gateway.evaluate_adversarial(
                                items=valid_rev_dicts, game_id=job.game_id, maturity_bucket=job.maturity_bucket
                            ).reviews
                        }
                        loc2_map = {
                            l_e.item_index: l_e
                            for l_e in self.gateway.evaluate_localizations(
                                items=valid_rev_dicts, game_id=job.game_id, maturity_bucket=job.maturity_bucket
                            ).evaluations
                        }
                        for pos, rec_idx in enumerate(valid_rev_indices):
                            rec = evaluated_records[rec_idx]
                            ind2 = ind2_map.get(pos)
                            adv2 = adv2_map.get(pos)
                            loc2 = loc2_map.get(pos)
                            if ind2 and adv2 and loc2:
                                dims2, min_s2, overall2 = _score_summary(ind2, loc2)
                                adv_ok2 = (
                                    adv2.would_players_enjoy
                                    and not adv2.sounds_ai_generated
                                    and not adv2.awkward_for_wrong_reasons
                                    and adv2.verdict == "accept"
                                )
                                rec["dims"] = dims2
                                rec["min_s"] = min_s2
                                rec["overall"] = overall2
                                rec["adv"] = adv2
                                rec["loc_e"] = loc2
                                rec["passed"] = min_s2 >= QUALITY_MIN_THRESHOLD and adv_ok2 and bool(loc2.preserves_meaning_and_humor)
                                rec["stage_log"].append("final_evaluator")
                            else:
                                rec["passed"] = False

                for rec in evaluated_records:
                    rej_reasons = []
                    if not rec["passed"]:
                        if rec["min_s"] < QUALITY_MIN_THRESHOLD:
                            rej_reasons.append(f"Minimum quality dimension {rec['min_s']} < {QUALITY_MIN_THRESHOLD}")
                        rej_reasons.extend(list(rec["adv"].failure_reasons or []))
                        rej_reasons.extend(list(rec["loc_e"].flags or []))

                    saved = self._save_evaluated_candidate(
                        job=job,
                        item=rec["item"],
                        dims=rec["dims"],
                        min_score=rec["min_s"],
                        overall=rec["overall"],
                        adv_item=rec["adv"],
                        loc_item=rec["loc_e"],
                        passed_all=rec["passed"],
                        revision_count=rec["rev_count"],
                        rejection_reasons=rej_reasons,
                        stage_log=rec["stage_log"],
                        c_hash=rec["c_hash"],
                        fp_en=rec["fp_en"],
                    )
                    if not saved:
                        summary["duplicates"] += 1
                        job.duplicate_count += 1
                        continue

                    existing_hashes.add(rec["c_hash"])
                    stems["en"].append((rec["item"].en, rec["fp_en"]))
                    stems["hinglish"].append((rec["item"].hinglish, rec["fp_hg"]))
                    openings.add(saved.opening_pattern)

                    if rec["passed"]:
                        summary["human_review_pending"] += 1
                        job.created_drafts_count += 1
                    else:
                        summary["rejected"] += 1
                        job.rejected_count += 1

            job.status = "completed"
            job.cursor_state = {
                **dict(job.cursor_state or {}),
                "quality_summary": summary,
            }
            job.save()
            return summary
        except GeminiUnavailableError as exc:
            job.status = "paused"
            job.last_error = str(exc)
            job.save(update_fields=["status", "last_error", "updated_at"])
            return summary

    def reevaluate_existing_templates(self, queryset, *, batch_size: int = 12) -> dict:
        if not self._explicit_gateway and not settings.GEMINI_STATIC_GENERATION_ENABLED:
            raise RuntimeError("Legacy multilingual evaluation is disabled.")
        """Re-score existing templates under the strict calibrated rubric (never lowering < 9 gate)."""
        templates = list(queryset.prefetch_related("localizations"))
        stats = {"evaluated": 0, "human_review_pending": 0, "rejected": 0}

        for start in range(0, len(templates), batch_size):
            chunk = templates[start : start + batch_size]
            eval_dicts = []
            valid_chunk = []
            for t in chunk:
                loc_objs = [
                    loc
                    for loc in t.localizations.all()
                    if not loc.is_archived and loc.locale in ("en", "hinglish")
                ]
                locs = {loc.locale: loc.prompt_text for loc in loc_objs}
                en_loc = next((loc for loc in loc_objs if loc.locale == "en"), None)
                en = locs.get("en", "")
                if not en:
                    continue
                en_options = list(en_loc.options_localized or []) if en_loc else []
                valid_chunk.append((t, locs, en_options))
                eval_dicts.append(
                    {
                        "en": en,
                        "hinglish": locs.get("hinglish", ""),
                        "options_en": en_options,
                        "game_id": t.game_id,
                        "maturity_bucket": t.maturity_bucket,
                        "primary_mood": t.primary_mood,
                        "targeting_type": t.targeting_type,
                        "allowed_relationships": t.allowed_relationships,
                        "physical_contact_type": t.physical_contact_type,
                    }
                )
            if not eval_dicts:
                continue

            # Group by first game/maturity note in prompt; evaluate chunk with independent critics
            ind_map = {
                e.item_index: e
                for e in self.gateway.evaluate_independent(
                    items=eval_dicts, game_id="mixed", maturity_bucket="mixed"
                ).evaluations
            }
            adv_map = {
                r.item_index: r
                for r in self.gateway.evaluate_adversarial(
                    items=eval_dicts, game_id="mixed", maturity_bucket="mixed"
                ).reviews
            }
            loc_map = {
                l_e.item_index: l_e
                for l_e in self.gateway.evaluate_localizations(
                    items=eval_dicts, game_id="mixed", maturity_bucket="mixed"
                ).evaluations
            }

            for idx, (t, locs, en_options) in enumerate(valid_chunk):
                ind = ind_map.get(idx)
                adv = adv_map.get(idx)
                loc_e = loc_map.get(idx)
                if not ind or not adv or not loc_e:
                    continue

                safety = screen_template_content(
                    locs.get("en", ""),
                    maturity_bucket=t.maturity_bucket,
                    mood_tags=t.mood_tags,
                    game_id=t.game_id,
                    prompt_kind=t.prompt_kind,
                    allowed_relationships=t.allowed_relationships,
                    physical_contact_type=t.physical_contact_type,
                    targeting_type=t.targeting_type,
                    options=en_options,
                    check_game_format=True,
                )
                dims, min_s, overall = _score_summary(ind, loc_e)
                adv_ok = (
                    adv.would_players_enjoy
                    and not adv.sounds_ai_generated
                    and not adv.awkward_for_wrong_reasons
                    and not adv.is_effective_duplicate
                    and adv.practical_to_perform
                    and adv.group_suitable
                    and adv.verdict == "accept"
                )
                passed = (
                    safety.passed
                    and min_s >= QUALITY_MIN_THRESHOLD
                    and adv_ok
                    and bool(loc_e.preserves_meaning_and_humor)
                )

                rej_reasons = list(safety.reasons) if not safety.passed else []
                if min_s < QUALITY_MIN_THRESHOLD:
                    rej_reasons.append(f"Minimum dimension score {min_s} < {QUALITY_MIN_THRESHOLD}")
                if not adv_ok:
                    rej_reasons.extend(list(adv.failure_reasons or [f"Adversarial verdict: {adv.verdict}"]))

                t.quality_score = overall
                t.rubric_version = RUBRIC_VERSION
                t.opening_pattern = extract_opening_pattern(locs.get("en", ""))
                t.lifecycle_state = (
                    LifecycleState.HUMAN_REVIEW_PENDING if passed else LifecycleState.REJECTED
                )
                if not passed:
                    t.review_status = ReviewStatus.REJECTED
                    t.localizations.filter(locale="en", is_archived=False).update(review_status=ReviewStatus.REJECTED)
                    stats["rejected"] += 1
                else:
                    t.review_status = ReviewStatus.DRAFT
                    t.localizations.filter(locale="en", is_archived=False).update(review_status=ReviewStatus.DRAFT)
                    stats["human_review_pending"] += 1
                t.save(
                    update_fields=[
                        "quality_score",
                        "rubric_version",
                        "opening_pattern",
                        "lifecycle_state",
                        "review_status",
                        "updated_at",
                    ]
                )

                ContentQualityEvaluation.objects.create(
                    template=t,
                    rubric_version=RUBRIC_VERSION,
                    generator_model=t.pack_version or "pilot-reeval",
                    evaluator_model=getattr(
                        self.gateway, "evaluator_model", settings.GEMINI_EVALUATOR_MODEL
                    ),
                    dimension_scores=dims,
                    min_dimension_score=min_s,
                    overall_score=overall,
                    adversarial_passed=adv_ok,
                    adversarial_verdict=adv.verdict,
                    adversarial_flags=list(adv.failure_reasons or []),
                    localization_scores={
                        "en": loc_e.en_naturalness,
                        "hinglish": loc_e.hinglish_naturalness,
                        "preserves_meaning_and_humor": loc_e.preserves_meaning_and_humor,
                        "flags": list(loc_e.flags or []),
                    },
                    rejection_reasons=rej_reasons,
                    passed_all_gates=passed,
                    stage_log=["en_hinglish_reeval", "format_check", "independent_eval", "adversarial_eval", "localization_eval"],
                )
                stats["evaluated"] += 1

        return stats
