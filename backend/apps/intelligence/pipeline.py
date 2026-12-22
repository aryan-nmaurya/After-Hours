from __future__ import annotations

import uuid

from django.conf import settings
from django.db import IntegrityError, transaction

from apps.content.models import (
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
from apps.intelligence.models import GenerationJob


def _minimum_age_for_bucket(bucket: str) -> int:
    if bucket == "adult":
        return 18
    if bucket == "teen":
        return 13
    return 0


def run_generation_batch(
    job: GenerationJob,
    *,
    gateway: GeminiGateway | None = None,
) -> GenerationJob:
    if gateway is None and not getattr(settings, "GEMINI_STATIC_GENERATION_ENABLED", False):
        job.status = "paused"
        job.last_error = (
            "External Gemini static generation is disabled (STATIC_GENERATION_MODE=direct_agent). "
            "Use import_authored_jsonl for agent-authored batches, or set GEMINI_STATIC_GENERATION_ENABLED=true."
        )
        job.save(update_fields=["status", "last_error", "updated_at"])
        return job
    gw = gateway or GeminiGateway()
    job.status = "running"
    job.save(update_fields=["status", "updated_at"])

    # Global cross-language semantic uniqueness across the entire library (en + hi + hinglish)
    existing_rows = list(
        QuestionTemplate.objects.values_list("canonical_hash", "semantic_cluster_id")
    )
    existing_hashes = {h for h, _ in existing_rows}
    existing_stems_by_locale: dict[str, list[tuple[str, str]]] = {
        "en": [],
        "hinglish": [],
    }
    for loc_code in ("en", "hinglish"):
        rows = QuestionLocalization.objects.filter(
            locale=loc_code, is_archived=False
        ).values_list("prompt_text", "template__semantic_cluster_id")[:2500]
        existing_stems_by_locale[loc_code] = [
            (txt, fp or compute_semantic_fingerprint(txt)) for txt, fp in rows
        ]

    try:
        empty_batches = 0
        while job.created_drafts_count < job.target_count:
            remaining = job.target_count - job.created_drafts_count
            request_size = min(max(job.batch_size, 5), max(3, remaining + 2))
            before_count = job.created_drafts_count
            batch = gw.generate_batch(
                game_id=job.game_id,
                prompt_kind=job.prompt_kind,
                maturity_bucket=job.maturity_bucket,
                batch_size=request_size,
                mood_hint=str((job.cursor_state or {}).get("mood_hint", "varied")),
                content_pack=job.content_pack,
                adult_category=job.adult_category,
            )

            if not batch.items:
                break

            for item in batch.items:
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
                ph_hg_ok, ph_hg_err = validate_placeholders(item.hinglish)
                if not ph_hg_ok:
                    safety_reasons = list(safety.reasons) + [
                        f"Localized placeholder invalid: {', '.join(ph_hg_err)}"
                    ]
                    job.rejected_count += 1
                    job.rejection_log.append({"text": item.en[:100], "reasons": safety_reasons})
                    continue

                if not safety.passed:
                    job.rejected_count += 1
                    job.rejection_log.append(
                        {"text": item.en[:100], "reasons": safety.reasons}
                    )
                    continue

                c_hash = compute_canonical_hash(job.game_id, item.en)
                fp_en = compute_semantic_fingerprint(item.en)
                fp_hg = compute_semantic_fingerprint(item.hinglish)

                is_dup = c_hash in existing_hashes
                if not is_dup:
                    is_dup = any(
                        is_near_duplicate(fp_en, ex_fp, item.en, ex_text)
                        for ex_text, ex_fp in existing_stems_by_locale["en"]
                    )
                if not is_dup:
                    is_dup = any(
                        is_near_duplicate(fp_hg, ex_fp, item.hinglish, ex_text)
                        for ex_text, ex_fp in existing_stems_by_locale["hinglish"]
                    )
                if is_dup:
                    job.duplicate_count += 1
                    continue

                try:
                    with transaction.atomic():
                        tmpl = QuestionTemplate.objects.create(
                            canonical_key=f"gem_{job.content_pack}_{job.game_id}_{job.maturity_bucket}_{uuid.uuid4().hex[:10]}",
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
                            intensity=item.intensity,
                            topic_tags=item.topic_tags,
                            placeholders=item.placeholders,
                            device_modes=["pass_the_phone", "multi_device", "tv_display"],
                            provenance=ProvenanceChoices.GEMINI,
                            # Quarantine rule: generated items start strictly as DRAFT
                            review_status=ReviewStatus.DRAFT,
                            canonical_hash=c_hash,
                            semantic_cluster_id=fp_en,
                            pack_version="gemini-draft",
                        )

                        QuestionLocalization.objects.create(
                            template=tmpl,
                            locale="en",
                            prompt_text=item.en,
                            secondary_text=item.secondary_en,
                            options_localized=item.options_en,
                            review_status=ReviewStatus.DRAFT,
                        )
                except IntegrityError:
                    job.duplicate_count += 1
                    continue

                existing_hashes.add(c_hash)
                existing_stems_by_locale["en"].append((item.en, fp_en))
                existing_stems_by_locale["hinglish"].append((item.hinglish, fp_hg))

                job.created_drafts_count += 1
                if job.created_drafts_count >= job.target_count:
                    break

            job.cursor_state = {
                **dict(job.cursor_state or {}),
                "last_batch_created": job.created_drafts_count,
                "hashes_seen": len(existing_hashes),
            }
            job.save()

            if job.created_drafts_count == before_count:
                empty_batches += 1
                if empty_batches >= 2:
                    break
            else:
                empty_batches = 0

        job.status = "completed"
        job.save(update_fields=["status", "updated_at"])
        return job

    except GeminiUnavailableError as exc:
        job.status = "paused"
        job.last_error = str(exc)
        job.save(update_fields=["status", "last_error", "updated_at"])
        return job
