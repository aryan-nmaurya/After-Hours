from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from django.db import IntegrityError, transaction
from pydantic import BaseModel, Field, ValidationError, model_validator

from apps.content.eligibility import FAMILY_RELATIONSHIPS, is_family_sensitive
from apps.content.models import (
    ContentPackChoices,
    LifecycleState,
    MaturityBucket,
    PhysicalContactChoices,
    ProvenanceChoices,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
    TargetingTypeChoices,
)
from apps.content.quotas import (
    ADULT_8K_CATEGORY_BREAKDOWN,
    EXPANSION_5K_QUOTAS,
    LOCALES,
    MOOD_TAGS,
    QUOTA_MATRIX,
    total_quota_summary,
)
from apps.content.readability import reading_report
from apps.content.validators import (
    asks_for_private_phone_content,
    compute_canonical_hash,
    compute_semantic_fingerprint,
    game_shape_problem,
    is_near_duplicate,
    screen_template_content,
)
from apps.intelligence.taxonomy import (
    MOOD_GAME_COMPATIBILITY,
    extract_opening_pattern,
)

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_VALID_RELATIONSHIPS = {
    "any",
    "friends",
    "best_friends",
    "partners",
    "spouses",
    "siblings",
    "parent_child",
    "child_parent",
    "relatives",
    "colleagues",
    "acquaintances",
    "unspecified",
}
_VALID_OPTION_GAMES = {"would_you_rather", "this_or_that", "friendship_test"}


class AuthoredLocalizations(BaseModel):
    en: str = Field(min_length=8, max_length=600)


class AuthoredOptions(BaseModel):
    en: list[str] = Field(default_factory=list)


class AuthoredTemplateRecord(BaseModel):
    """Strict schema for direct agent-authored JSONL question templates (English only)."""

    canonical_key: str = Field(min_length=4, max_length=120, pattern=r"^[a-z0-9][a-z0-9_\-]*$")
    content_pack: Literal["core_20k", "adult_relationship_5k"] = "core_20k"
    adult_category: str = ""
    game_id: str
    prompt_kind: str
    maturity_bucket: Literal["normal", "teen", "adult"]
    targeting_type: Literal[
        "INDIVIDUAL",
        "PAIR",
        "MULTI_PAIR",
        "SUBGROUP",
        "ALL_PLAYERS",
        "TEAM",
        "COUPLE_VS_COUPLE",
    ]
    min_eligible_pairs: int = Field(default=0, ge=0, le=10)
    allowed_relationships: list[str] = Field(default_factory=lambda: ["any"])
    prohibited_relationships: list[str] = Field(default_factory=list)
    physical_contact_type: Literal[
        "none", "light", "hug", "forehead_cheek_kiss", "lip_kiss"
    ] = "none"
    romantic_contact: bool = False
    requires_mutual_willingness: bool = False
    privacy_level: Literal["public", "private_handoff"] = "public"
    group_size_min: int = Field(default=2, ge=2, le=20)
    group_size_max: int = Field(default=20, ge=2, le=20)
    primary_mood: str
    mood_tags: list[str] = Field(min_length=1)
    intensity: int = Field(ge=1, le=5)
    topic_tags: list[str] = Field(default_factory=list)
    concept_family: str = Field(min_length=2, max_length=48)
    entertainment_style: str = "social_spark"
    surprise_eligible: bool = True
    timer_hint_seconds: int | None = Field(default=None, ge=5, le=300)
    coordination_mode: Literal["engine_tracked", "table_coordinated"] | None = None
    cvc_meta: dict[str, str] | None = None
    localizations: AuthoredLocalizations
    options: AuthoredOptions = Field(default_factory=AuthoredOptions)
    batch_id: str = "manual"
    pack_version: str = "agent-v1"

    @model_validator(mode="after")
    def _validate_structure(self) -> AuthoredTemplateRecord:
        if self.group_size_min > self.group_size_max:
            raise ValueError("group_size_min cannot exceed group_size_max.")
        if (self.game_id, self.prompt_kind) not in QUOTA_MATRIX:
            raise ValueError(f"Unknown (game_id, prompt_kind): ({self.game_id}, {self.prompt_kind}).")
        if self.primary_mood not in MOOD_TAGS:
            raise ValueError(f"Invalid primary_mood: {self.primary_mood}.")
        invalid_moods = [m for m in self.mood_tags if m not in MOOD_TAGS]
        if invalid_moods:
            raise ValueError(f"Invalid mood_tags: {invalid_moods}.")
        if self.primary_mood not in self.mood_tags:
            self.mood_tags = [self.primary_mood] + list(self.mood_tags)
        if self.content_pack == "adult_relationship_5k":
            if self.maturity_bucket != "adult":
                raise ValueError("adult_relationship_5k items must use maturity_bucket='adult'.")
            if self.adult_category not in EXPANSION_5K_QUOTAS:
                raise ValueError(f"Invalid 5K adult_category: {self.adult_category}.")
        elif self.maturity_bucket == "adult" and self.adult_category:
            if self.adult_category not in ADULT_8K_CATEGORY_BREAKDOWN:
                raise ValueError(f"Invalid core 8K adult_category: {self.adult_category}.")
        bad_rels = [r for r in self.allowed_relationships if r not in _VALID_RELATIONSHIPS]
        if bad_rels:
            raise ValueError(f"Invalid allowed_relationships: {bad_rels}.")
        if self.targeting_type in {"MULTI_PAIR", "COUPLE_VS_COUPLE"} and self.min_eligible_pairs < 2:
            self.min_eligible_pairs = 2
        if self.targeting_type in {"MULTI_PAIR", "COUPLE_VS_COUPLE"} and self.group_size_min < 4:
            self.group_size_min = 4
        if self.game_id in _VALID_OPTION_GAMES:
            if len(self.options.en) < 2:
                raise ValueError(f"{self.game_id} requires at least two English options.")
        return self


def _minimum_age_for_bucket(bucket: str) -> int:
    if bucket == "adult":
        return 18
    if bucket == "teen":
        return 13
    return 0


def _validate_record_deterministically(record: AuthoredTemplateRecord) -> list[str]:
    reasons: list[str] = []
    en_text = record.localizations.en.strip()
    if any(_DEVANAGARI_RE.search(text) for text in [en_text, *record.options.en]):
        reasons.append("Use conversational English for the prompt and options.")

    # Game-mood compatibility
    allowed_moods_for_game = MOOD_GAME_COMPATIBILITY.get(record.game_id)
    if allowed_moods_for_game is not None and record.primary_mood not in allowed_moods_for_game:
        reasons.append(
            f"primary_mood '{record.primary_mood}' is incompatible with game '{record.game_id}'."
        )

    if record.physical_contact_type != "none" and not record.requires_mutual_willingness:
        reasons.append("Physical-contact challenges must set requires_mutual_willingness=true.")

    # Stage 5 strict import-time enforcement (prevent issues at authoring/import, not retrospectively)
    if record.maturity_bucket == "normal":
        if record.intensity > 2:
            reasons.append("Normal bucket intensity must be 1 or 2.")
        if record.primary_mood in {"spicy", "romantic", "reckless"}:
            reasons.append(f"Normal bucket cannot use mood '{record.primary_mood}'.")
    elif record.maturity_bucket == "teen":
        if record.intensity > 3:
            reasons.append("Teen bucket intensity must be 1, 2, or 3.")
        if record.primary_mood == "spicy":
            reasons.append("Teen bucket cannot use mood 'spicy'.")

    if is_family_sensitive(
        content_pack=record.content_pack,
        primary_mood=record.primary_mood,
        mood_tags=record.mood_tags,
        adult_category=record.adult_category,
        romantic_contact=record.romantic_contact,
        physical_contact_type=record.physical_contact_type,
        texts=[en_text, *record.options.en],
    ):
        proh_set = set(record.prohibited_relationships or [])
        allowed_set = set(record.allowed_relationships or [])
        if not FAMILY_RELATIONSHIPS.issubset(proh_set):
            reasons.append(
                "Romantic, flirting or contact cards must explicitly include all family types in prohibited_relationships."
            )
        if not allowed_set or "any" in allowed_set or (allowed_set & FAMILY_RELATIONSHIPS):
            reasons.append(
                "Romantic, flirting or contact cards must not use 'any' or family types in allowed_relationships."
            )

    if record.physical_contact_type in {"hug", "forehead_cheek_kiss", "lip_kiss"}:
        en_low = en_text.lower()
        if record.physical_contact_type == "lip_kiss" and record.intensity != 5:
            reasons.append("lip_kiss dares must be calibrated at intensity=5.")
        if record.physical_contact_type == "forehead_cheek_kiss" and record.intensity < 4:
            reasons.append("forehead_cheek_kiss dares must be calibrated at intensity>=4.")
        if re.search(r"\b(on the count of three|count down from three|3-2-1)\b", en_low):
            reasons.append("Contact dares must not include synchronized countdown pressure.")
        if not re.search(r"\b(optional|skip|decline)\b", en_low):
            reasons.append("Contact dares must include explicit voluntary opt-out wording.")
        if record.targeting_type == "MULTI_PAIR" and not re.search(
            r"\b(each couple|within each pair|each pair)\b", en_low
        ):
            reasons.append("MULTI_PAIR contact dares must specify consent within each couple.")

    if record.game_id == "five_second_rule" and record.timer_hint_seconds != 5:
        reasons.append("five_second_rule templates must set timer_hint_seconds=5.")

    if asks_for_private_phone_content(en_text, record.options.en):
        reasons.append("Cards must not ask players to show, read or hand over content from their phone.")

    shape = game_shape_problem(record.game_id, en_text, record.options.en)
    if shape:
        reasons.append(shape)

    safety = screen_template_content(
        en_text,
        maturity_bucket=record.maturity_bucket,
        mood_tags=record.mood_tags,
        game_id=record.game_id,
        prompt_kind=record.prompt_kind,
        allowed_relationships=record.allowed_relationships,
        physical_contact_type=record.physical_contact_type,
        targeting_type=record.targeting_type,
        options=record.options.en,
        check_game_format=True,
    )
    if not safety.passed:
        reasons.extend(safety.reasons)

    return reasons


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_existing_dedup_index() -> tuple[set[str], set[str], dict[str, list[tuple[str, str]]]]:
    existing_keys = set(QuestionTemplate.objects.values_list("canonical_key", flat=True))
    existing_hashes = set(QuestionTemplate.objects.values_list("canonical_hash", flat=True))
    stems: dict[str, list[tuple[str, str]]] = {"en": []}
    for loc_code in LOCALES:
        rows = QuestionLocalization.objects.filter(
            locale=loc_code, is_archived=False
        ).values_list("prompt_text", "template__semantic_cluster_id")
        stems[loc_code] = [(t, fp or compute_semantic_fingerprint(t)) for t, fp in rows]
    return existing_keys, existing_hashes, stems


def _build_manifest_payload(
    *,
    manifest_path: Path,
    batch_reports: list[dict],
) -> dict:
    existing_manifest: dict = {}
    if manifest_path.exists():
        try:
            existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            existing_manifest = {}

    batches_map: dict[str, dict] = dict(existing_manifest.get("batches") or {})
    for rep in batch_reports:
        batches_map[rep["batch_file"]] = rep

    # Live DB counts for direct agent-authored templates (never counting rejected or synthetic)
    agent_qs = QuestionTemplate.objects.filter(
        provenance=ProvenanceChoices.AGENT, is_synthetic=False
    ).exclude(review_status=ReviewStatus.REJECTED)
    by_alloc = Counter()
    by_game = Counter()
    by_mood = Counter()
    by_targeting = Counter()
    by_intensity = Counter()
    by_lifecycle = Counter()
    by_review = Counter()
    for row in agent_qs.values(
        "content_pack",
        "maturity_bucket",
        "game_id",
        "primary_mood",
        "targeting_type",
        "intensity",
        "lifecycle_state",
        "review_status",
    ):
        by_alloc[f"{row['content_pack']}:{row['maturity_bucket']}"] += 1
        by_game[row["game_id"]] += 1
        by_mood[row["primary_mood"]] += 1
        by_targeting[row["targeting_type"]] += 1
        by_intensity[str(row["intensity"])] += 1
        by_lifecycle[row["lifecycle_state"]] += 1
        by_review[row["review_status"]] += 1

    quotas = total_quota_summary()
    total_valid = agent_qs.count()
    approved_agent = agent_qs.filter(review_status=ReviewStatus.APPROVED).count()

    return {
        "schema_version": "agent-authoring-manifest-v1",
        "generation_mode": "direct_agent",
        "external_gemini_calls_used": 0,
        "active_locales": list(LOCALES),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "targets": {
            "core_normal": quotas["core_20k"]["normal"],
            "core_teen": quotas["core_20k"]["teen"],
            "core_adult": quotas["core_20k"]["adult"],
            "adult_relationship_5k": quotas["expansion_5k"]["total"],
            "total_master_templates": quotas["combined"]["total"],
            "total_localized_entries": quotas["combined"]["localized_total"],
        },
        "progress": {
            "authored_valid_non_rejected": total_valid,
            "authored_approved_by_human": approved_agent,
            "remaining_to_target": max(0, quotas["combined"]["total"] - total_valid),
            "remaining_human_approvals": max(0, quotas["combined"]["total"] - approved_agent),
            "by_allocation": dict(sorted(by_alloc.items())),
            "by_game": dict(sorted(by_game.items())),
            "by_mood": dict(sorted(by_mood.items())),
            "by_targeting": dict(sorted(by_targeting.items())),
            "by_intensity": dict(sorted(by_intensity.items())),
            "by_lifecycle_state": dict(sorted(by_lifecycle.items())),
            "by_review_status": dict(sorted(by_review.items())),
        },
        "batches": dict(sorted(batches_map.items())),
    }


def validate_and_import_authored_files(
    paths: list[Path],
    *,
    dry_run: bool = False,
    manifest_path: Path | None = None,
    ignore_existing_keys: bool = False,
) -> dict:
    """Validate and optionally import direct agent-authored JSONL batches into draft/human_review_pending."""
    existing_keys, existing_hashes, stems = _load_existing_dedup_index()
    summary = {
        "dry_run": dry_run,
        "files_processed": 0,
        "total_rows": 0,
        "valid_ready_or_imported": 0,
        "duplicates": 0,
        "rejected": 0,
        "auto_approved": 0,
        "external_api_calls": 0,
        "batch_reports": [],
        "failures": [],
    }

    for path in paths:
        lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        rep = {
            "batch_file": str(path).replace("\\", "/"),
            "sha256": _file_sha256(path),
            "rows": len(lines),
            "valid": 0,
            "duplicates": 0,
            "rejected": 0,
            "dry_run": dry_run,
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "coverage": {
                "allocations": Counter(),
                "games": Counter(),
                "moods": Counter(),
                "targeting": Counter(),
                "intensity": Counter(),
            },
        }
        summary["files_processed"] += 1

        for line_no, raw_line in enumerate(lines, start=1):
            summary["total_rows"] += 1
            try:
                payload = json.loads(raw_line)
                record = AuthoredTemplateRecord.model_validate(payload)
            except (json.JSONDecodeError, ValidationError) as exc:
                rep["rejected"] += 1
                summary["rejected"] += 1
                summary["failures"].append(
                    {"file": path.name, "line": line_no, "kind": "schema", "reasons": [str(exc)]}
                )
                continue

            if not ignore_existing_keys and record.canonical_key in existing_keys:
                rep["duplicates"] += 1
                summary["duplicates"] += 1
                summary["failures"].append(
                    {
                        "file": path.name,
                        "line": line_no,
                        "key": record.canonical_key,
                        "kind": "duplicate_key",
                        "reasons": [f"canonical_key '{record.canonical_key}' already exists."],
                    }
                )
                continue

            det_errors = _validate_record_deterministically(record)
            # New cards must be plain English. Kept apart from the safety rules above so that
            # re-auditing stored cards reports safety and reading level separately.
            reading = reading_report(record.localizations.en, record.options.en)
            if reading.level == "rewrite":
                det_errors.append("Not plain English enough: " + "; ".join(reading.reasons))
            if det_errors:
                rep["rejected"] += 1
                summary["rejected"] += 1
                summary["failures"].append(
                    {
                        "file": path.name,
                        "line": line_no,
                        "key": record.canonical_key,
                        "kind": "validation",
                        "reasons": det_errors,
                    }
                )
                continue

            en_text = record.localizations.en.strip()
            c_hash = compute_canonical_hash(record.game_id, en_text)
            fp_en = compute_semantic_fingerprint(en_text)

            dup_reason = ""
            if c_hash in existing_hashes:
                dup_reason = "Exact canonical_hash duplicate across library/batch."
            else:
                for prev_en, prev_fp in stems["en"]:
                    if is_near_duplicate(fp_en, prev_fp, en_text, prev_en):
                        dup_reason = f"Semantic EN near-duplicate of: {prev_en[:80]}"
                        break
            if dup_reason:
                rep["duplicates"] += 1
                summary["duplicates"] += 1
                summary["failures"].append(
                    {
                        "file": path.name,
                        "line": line_no,
                        "key": record.canonical_key,
                        "kind": "semantic_duplicate",
                        "reasons": [dup_reason],
                    }
                )
                continue

            # Passed every deterministic schema, format, safety, consent, placeholder, and dedup gate!
            if not dry_run:
                placeholders = sorted(set(re.findall(r"\{([a-zA-Z0-9_]+)\}", en_text)))
                targeting_roles = (
                    "pair"
                    if record.targeting_type in {TargetingTypeChoices.PAIR, TargetingTypeChoices.MULTI_PAIR, TargetingTypeChoices.COUPLE_VS_COUPLE}
                    else "none"
                )
                try:
                    with transaction.atomic():
                        tmpl = QuestionTemplate.objects.create(
                            canonical_key=record.canonical_key,
                            content_pack=(
                                ContentPackChoices.ADULT_RELATIONSHIP_5K
                                if record.content_pack == "adult_relationship_5k"
                                else ContentPackChoices.CORE_20K
                            ),
                            adult_category=record.adult_category,
                            game_id=record.game_id,
                            prompt_kind=record.prompt_kind,
                            maturity_bucket=MaturityBucket(record.maturity_bucket),
                            minimum_age=_minimum_age_for_bucket(record.maturity_bucket),
                            targeting_type=TargetingTypeChoices(record.targeting_type),
                            min_eligible_pairs=record.min_eligible_pairs,
                            allowed_relationships=record.allowed_relationships,
                            prohibited_relationships=record.prohibited_relationships,
                            targeting_roles=targeting_roles,
                            physical_contact_type=PhysicalContactChoices(record.physical_contact_type),
                            romantic_contact=record.romantic_contact,
                            requires_mutual_willingness=record.requires_mutual_willingness,
                            privacy_level=record.privacy_level,
                            group_size_min=record.group_size_min,
                            group_size_max=record.group_size_max,
                            primary_mood=record.primary_mood,
                            mood_tags=record.mood_tags,
                            mood_weights={m: (1.0 if m == record.primary_mood else 0.6) for m in record.mood_tags},
                            surprise_eligible=record.surprise_eligible,
                            entertainment_style=record.entertainment_style,
                            intensity=record.intensity,
                            topic_tags=record.topic_tags,
                            placeholders=placeholders,
                            option_schema={
                                "coordination_mode": (
                                    record.coordination_mode
                                    or (
                                        "table_coordinated"
                                        if record.targeting_type in {"MULTI_PAIR", "COUPLE_VS_COUPLE", "TEAM", "SUBGROUP"}
                                        else "engine_tracked"
                                    )
                                ),
                                **({"cvc_meta": record.cvc_meta} if record.cvc_meta else {}),
                            },
                            timer_hint_seconds=record.timer_hint_seconds,
                            provenance=ProvenanceChoices.AGENT,
                            # STRICT: Never auto-approve agent-authored content & never fabricate numeric quality_score!
                            review_status=ReviewStatus.DRAFT,
                            lifecycle_state=LifecycleState.HUMAN_REVIEW_PENDING,
                            quality_score=None,
                            concept_family=record.concept_family,
                            opening_pattern=extract_opening_pattern(en_text),
                            rubric_version="agent-v1",
                            safety_version="v2",
                            canonical_hash=c_hash,
                            semantic_cluster_id=fp_en,
                            pack_version=record.pack_version,
                            is_synthetic=False,
                        )
                        QuestionLocalization.objects.create(
                            template=tmpl,
                            locale="en",
                            prompt_text=en_text,
                            options_localized=record.options.en,
                            review_status=ReviewStatus.DRAFT,
                            is_archived=False,
                        )
                except IntegrityError as exc:
                    rep["duplicates"] += 1
                    summary["duplicates"] += 1
                    summary["failures"].append(
                        {
                            "file": path.name,
                            "line": line_no,
                            "key": record.canonical_key,
                            "kind": "integrity_duplicate",
                            "reasons": [str(exc)],
                        }
                    )
                    continue

            existing_keys.add(record.canonical_key)
            existing_hashes.add(c_hash)
            stems["en"].append((en_text, fp_en))
            rep["valid"] += 1
            summary["valid_ready_or_imported"] += 1
            rep["coverage"]["allocations"][f"{record.content_pack}:{record.maturity_bucket}"] += 1
            rep["coverage"]["games"][record.game_id] += 1
            rep["coverage"]["moods"][record.primary_mood] += 1
            rep["coverage"]["targeting"][record.targeting_type] += 1
            rep["coverage"]["intensity"][str(record.intensity)] += 1

        rep["coverage"] = {k: dict(v) for k, v in rep["coverage"].items()}
        summary["batch_reports"].append(rep)

    if manifest_path is not None and not dry_run:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        payload = _build_manifest_payload(
            manifest_path=manifest_path,
            batch_reports=summary["batch_reports"],
        )
        manifest_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        summary["manifest_path"] = str(manifest_path).replace("\\", "/")

    return summary
