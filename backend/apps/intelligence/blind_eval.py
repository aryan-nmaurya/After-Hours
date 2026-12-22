from __future__ import annotations

from apps.content.models import QuestionTemplate
from apps.content.retrieval import parse_couple_vs_couple_meta


def serialize_template_for_blind_eval(
    template: QuestionTemplate,
    *,
    en_text: str,
    en_options: list[str] | None = None,
) -> dict:
    """Anonymized card serializer for blind editorial evaluation.

    Includes all gameplay-critical mechanics (options, timers, coordination mode,
    CVC structured metadata, and contact/consent flags) while omitting provenance
    and canonical keys so judges remain strictly blind.
    """
    opt_schema = template.option_schema if isinstance(template.option_schema, dict) else {}
    table_targeting = {"MULTI_PAIR", "COUPLE_VS_COUPLE", "TEAM", "SUBGROUP"}
    default_coord = "table_coordinated" if template.targeting_type in table_targeting else "engine_tracked"
    return {
        "game": template.game_id,
        "prompt_kind": template.prompt_kind,
        "mood": template.primary_mood,
        "bucket": template.maturity_bucket,
        "intensity": template.intensity,
        "targeting": template.targeting_type,
        "coord": str(opt_schema.get("coordination_mode") or default_coord),
        "timer_hint_seconds": template.timer_hint_seconds,
        "cvc_meta": parse_couple_vs_couple_meta(
            en_text, targeting_type=template.targeting_type, stored_meta=opt_schema.get("cvc_meta"),
        ),
        "privacy_level": template.privacy_level,
        "allowed_relationships": sorted(template.allowed_relationships or []),
        "prohibited_relationships": sorted(template.prohibited_relationships or []),
        "min_eligible_pairs": template.min_eligible_pairs,
        "group_size": [template.group_size_min, template.group_size_max],
        "physical_contact_type": template.physical_contact_type,
        "requires_mutual_willingness": bool(template.requires_mutual_willingness),
        "en": en_text,
        "options": {
            "en": list(en_options or []),
        },
    }
