from __future__ import annotations

import html
import random
from dataclasses import dataclass

from apps.content.eligibility import (
    blocked_in_family_setting,
    effective_prohibited_relationships,
    needs_confirmed_couple,
    room_has_family,
)
from apps.content.models import MaturityBucket, QuestionLocalization, QuestionTemplate, ReviewStatus
from apps.players.models import AgeBand, PlayerProfile
from apps.relationships.models import PROHIBITED_ROMANTIC_RELATIONSHIPS, PlayerRelationship
from apps.relationships.services import resolve_pair_from_map


@dataclass
class SelectedPrompt:
    template: QuestionTemplate
    localization: QuestionLocalization
    target_player: PlayerProfile | None
    rendered_text: str
    secondary_text: str
    options: list[str]
    relationship_badge: str | None


def compute_max_allowed_maturity(players: list[PlayerProfile]) -> str:
    if not players:
        return MaturityBucket.NORMAL
    bands = {p.age_band for p in players}
    if AgeBand.CHILD in bands or AgeBand.UNKNOWN in bands:
        return MaturityBucket.NORMAL
    if AgeBand.TEEN in bands:
        return MaturityBucket.TEEN
    if all(p.age_band == AgeBand.ADULT and p.adult_verified for p in players):
        return MaturityBucket.ADULT
    return MaturityBucket.TEEN


def allowed_maturity_buckets(session_mode: str) -> list[str]:
    if session_mode == MaturityBucket.NORMAL:
        return [MaturityBucket.NORMAL]
    if session_mode == MaturityBucket.TEEN:
        return [MaturityBucket.NORMAL, MaturityBucket.TEEN]
    if session_mode == MaturityBucket.ADULT:
        return [MaturityBucket.NORMAL, MaturityBucket.TEEN, MaturityBucket.ADULT]
    return [MaturityBucket.NORMAL]


def render_prompt_text(
    template_text: str,
    *,
    player_name: str = "Player",
    target_name: str = "Someone",
    partner_name: str | None = None,
    sibling_name: str | None = None,
    friend_name: str | None = None,
) -> str:
    safe_map = {
        "player_name": html.escape(player_name),
        "target_name": html.escape(target_name),
        "partner_name": html.escape(partner_name or target_name),
        "sibling_name": html.escape(sibling_name or target_name),
        "friend_name": html.escape(friend_name or target_name),
    }
    rendered = template_text
    for key, val in safe_map.items():
        rendered = rendered.replace(f"{{{key}}}", val)
    return rendered


def _build_relationship_map(owner, player_ids: list[str]) -> dict[tuple[str, str], PlayerRelationship]:
    rels = PlayerRelationship.objects.filter(
        owner=owner,
        player_a_id__in=player_ids,
        player_b_id__in=player_ids,
    )
    return {(str(r.player_a_id), str(r.player_b_id)): r for r in rels}


def _find_valid_target(
    template: QuestionTemplate,
    active_player: PlayerProfile | None,
    players: list[PlayerProfile],
    rel_map: dict[tuple[str, str], PlayerRelationship],
) -> tuple[bool, PlayerProfile | None, str | None]:
    allowed_rels = set(template.allowed_relationships or ["any"])
    prohibited_rels = effective_prohibited_relationships(template)
    if room_has_family(rel_map, [str(p.id) for p in players]) and blocked_in_family_setting(template):
        return False, None, None
    requires_pair = template.targeting_roles == "pair" or "{target_name}" in (
        template.placeholders or []
    )

    if not requires_pair:
        # Group / single prompt: nobody in the room may hold a prohibited relationship
        if (prohibited_rels or "any" not in allowed_rels) and len(players) >= 2:
            for i in range(len(players)):
                for j in range(i + 1, len(players)):
                    res = resolve_pair_from_map(rel_map, str(players[i].id), str(players[j].id))
                    if res.all_labels & prohibited_rels:
                        return False, None, None
        return True, None, None

    if not active_player or len(players) < 2:
        return False, None, None

    candidates: list[tuple[PlayerProfile, str | None]] = []
    for other in players:
        if str(other.id) == str(active_player.id):
            continue
        res = resolve_pair_from_map(rel_map, str(active_player.id), str(other.id))
        if res.all_labels & prohibited_rels:
            continue
        if needs_confirmed_couple(template) and not res.is_romantic_eligible:
            continue
        if "any" in allowed_rels:
            # Universal prompt still respects prohibited romantic relations if marked romantic
            if "romantic" in (template.mood_tags or []) and (res.all_labels & PROHIBITED_ROMANTIC_RELATIONSHIPS):
                continue
            badge = res.label_a_to_b if res.is_known else None
            candidates.append((other, badge))
            continue

        if res.is_known and (res.all_labels & allowed_rels):
            # Sensitive romantic relationships strictly require confirmed romantic eligibility
            if (allowed_rels & {"partners", "spouses"}) and not res.is_romantic_eligible:
                continue
            candidates.append((other, res.label_a_to_b))

    if not candidates:
        return False, None, None
    picked, badge = candidates[0]
    return True, picked, badge


def select_eligible_template(
    *,
    owner,
    game_id: str,
    maturity_mode: str,
    locale: str,
    players: list[PlayerProfile],
    active_player: PlayerProfile | None = None,
    prompt_kind: str | None = None,
    exclude_template_ids: set[str] | None = None,
    preferred_moods: list[str] | None = None,
    max_intensity: int = 5,
    rng: random.Random | None = None,
) -> SelectedPrompt | None:
    if not players:
        return None
    rng = rng or random.Random()
    exclude_ids = exclude_template_ids or set()

    # Cap session mode by actual participant ages
    capped_mode = compute_max_allowed_maturity(players)
    mode_order = [MaturityBucket.NORMAL, MaturityBucket.TEEN, MaturityBucket.ADULT]
    effective_mode = (
        session_mode
        if mode_order.index(session_mode := maturity_mode) <= mode_order.index(capped_mode)
        else capped_mode
    )
    allowed_buckets = allowed_maturity_buckets(effective_mode)

    known_ages = [p.age for p in players if p.age is not None]
    min_group_age = min(known_ages) if known_ages else (18 if effective_mode == "adult" else 13 if effective_mode == "teen" else 0)
    max_group_age = max(known_ages) if known_ages else min_group_age

    # Comfort boundaries intersection (most restrictive wins)
    excluded_topics: set[str] = set()
    effective_intensity = max_intensity
    for p in players:
        cb = p.comfort_boundaries or {}
        for t in cb.get("excluded_topics", []):
            excluded_topics.add(str(t).lower())
        p_max = cb.get("max_intensity", 5)
        try:
            effective_intensity = min(effective_intensity, int(p_max))
        except (TypeError, ValueError):
            pass

    qs = (
        QuestionTemplate.objects.filter(
            game_id=game_id,
            review_status=ReviewStatus.APPROVED,
            is_synthetic=False,
            localizations__locale="en",
            localizations__is_archived=False,
            localizations__review_status=ReviewStatus.APPROVED,
            maturity_bucket__in=allowed_buckets,
            minimum_age__lte=min_group_age,
            intensity__lte=effective_intensity,
            group_size_min__lte=len(players),
            group_size_max__gte=len(players),
        )
        .distinct()
        .prefetch_related("localizations")
        .order_by("exposure_count", "id")
    )
    if prompt_kind:
        qs = qs.filter(prompt_kind=prompt_kind)
    if exclude_ids:
        qs = qs.exclude(id__in=exclude_ids)

    player_ids = [str(p.id) for p in players]
    rel_map = _build_relationship_map(owner, player_ids)

    preferred_mood_set = {m.lower() for m in (preferred_moods or [])}
    scored_candidates: list[tuple[int, QuestionTemplate, QuestionLocalization, PlayerProfile | None, str | None]] = []

    for tmpl in qs[:250]:
        if tmpl.maximum_age_if_applicable is not None and max_group_age > tmpl.maximum_age_if_applicable:
            continue
        topics = {str(t).lower() for t in (tmpl.topic_tags or [])}
        if topics & excluded_topics:
            continue

        loc = next(
            (
                item for item in tmpl.localizations.all()
                if item.locale == "en" and not item.is_archived and item.review_status == ReviewStatus.APPROVED
            ),
            None,
        )
        if not loc:
            continue

        ok_target, target_player, badge = _find_valid_target(tmpl, active_player, players, rel_map)
        if not ok_target:
            continue

        mood_overlap = len(preferred_mood_set & {m.lower() for m in (tmpl.mood_tags or [])})
        score = (mood_overlap * 10) - tmpl.exposure_count
        scored_candidates.append((score, tmpl, loc, target_player, badge))

    if not scored_candidates:
        return None

    scored_candidates.sort(key=lambda item: -item[0])
    top_slice = scored_candidates[: min(10, len(scored_candidates))]
    _, chosen_tmpl, chosen_loc, chosen_target, chosen_badge = rng.choice(top_slice)

    active_name = active_player.display_name if active_player else players[0].display_name
    target_name = chosen_target.display_name if chosen_target else players[-1].display_name

    return SelectedPrompt(
        template=chosen_tmpl,
        localization=chosen_loc,
        target_player=chosen_target,
        rendered_text=render_prompt_text(
            chosen_loc.prompt_text,
            player_name=active_name,
            target_name=target_name,
        ),
        secondary_text=render_prompt_text(
            chosen_loc.secondary_text,
            player_name=active_name,
            target_name=target_name,
        )
        if chosen_loc.secondary_text
        else "",
        options=[
            render_prompt_text(str(opt), player_name=active_name, target_name=target_name)
            for opt in (chosen_loc.options_localized or [])
        ],
        relationship_badge=chosen_badge,
    )
