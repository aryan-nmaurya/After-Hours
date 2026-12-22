"""Which cards must never reach family members.

The game engine applies this to every card, so a card with missing or wrong
`prohibited_relationships` metadata is still withheld. The importer uses the
same rule, so new cards must also record the exclusion.
"""

from __future__ import annotations

import re

from apps.relationships.models import PROHIBITED_ROMANTIC_RELATIONSHIPS
from apps.relationships.services import resolve_pair_from_map

FAMILY_RELATIONSHIPS = frozenset(str(label) for label in PROHIBITED_ROMANTIC_RELATIONSHIPS)
ROMANTIC_CATEGORIES = frozenset(
    {"romantic_flirting", "dating_experiences", "couple_challenges", "multi_couple_group"}
)
SENSITIVE_MOODS = frozenset({"romantic", "spicy"})
COUPLE_LABELS = frozenset({"partners", "spouses"})
COUPLE_TARGETING = frozenset({"PAIR", "MULTI_PAIR", "COUPLE_VS_COUPLE"})
# A safety net for cards tagged with an innocent mood. A false match only hides a card from family groups.
ROMANTIC_WORDING = re.compile(
    r"\b(kiss\w*|flirt\w*|a crush|crush on|hook(ed|ing)? up|mak(e|ing) out|sexy|seduc\w*|"
    r"turns? (you|me) on|first dates?|situationship\w*|dating (app|profile)s?)\b",
    re.IGNORECASE,
)


def is_family_sensitive(
    *,
    content_pack: str,
    primary_mood: str,
    mood_tags: list[str] | None,
    adult_category: str,
    romantic_contact: bool,
    physical_contact_type: str,
    texts: list[str],
) -> bool:
    moods = {str(mood).lower() for mood in [primary_mood, *(mood_tags or [])]}
    return bool(
        "5k" in str(content_pack)
        or romantic_contact
        or (physical_contact_type or "none") != "none"
        or moods & SENSITIVE_MOODS
        or adult_category in ROMANTIC_CATEGORIES
        or any(ROMANTIC_WORDING.search(text) for text in texts)
    )


def _card_texts(template) -> list[str]:
    texts = []
    for localization in template.localizations.all():  # prefetched by both callers
        if localization.locale == "en" and not localization.is_archived:
            texts.append(localization.prompt_text)
            texts.extend(str(option) for option in (localization.options_localized or []))
    return texts


def _is_sensitive(template) -> bool:
    return is_family_sensitive(
        content_pack=template.content_pack,
        primary_mood=template.primary_mood,
        mood_tags=template.mood_tags,
        adult_category=template.adult_category,
        romantic_contact=template.romantic_contact,
        physical_contact_type=template.physical_contact_type,
        texts=_card_texts(template),
    )


def effective_prohibited_relationships(template) -> set[str]:
    """The card's own exclusions, plus every family type when the card is romantic in any way."""
    prohibited = {str(label) for label in (template.prohibited_relationships or [])}
    if _is_sensitive(template):
        prohibited |= FAMILY_RELATIONSHIPS
    return prohibited


def needs_confirmed_couple(template) -> bool:
    """Kissing and romantic contact are only ever offered to a confirmed adult couple."""
    return bool(template.romantic_contact or "kiss" in (template.physical_contact_type or ""))


def room_has_family(rel_map, player_ids: list[str]) -> bool:
    return any(
        resolve_pair_from_map(rel_map, a, b).all_labels & FAMILY_RELATIONSHIPS
        for index, a in enumerate(player_ids)
        for b in player_ids[index + 1:]
    )


def blocked_in_family_setting(template) -> bool:
    """With relatives in the room, only a mild question put to a couple may be romantic."""
    if not _is_sensitive(template):
        return False
    allowed = {str(label) for label in (template.allowed_relationships or [])}
    couple_only = bool(allowed) and allowed <= COUPLE_LABELS and (
        template.targeting_type in COUPLE_TARGETING or template.targeting_roles == "pair"
    )
    moods = {str(mood).lower() for mood in [template.primary_mood, *(template.mood_tags or [])]}
    intimate = (
        (template.physical_contact_type or "none") != "none"
        or template.romantic_contact
        or "spicy" in moods
        or (template.intensity or 1) >= 4
    )
    return intimate or not couple_only
