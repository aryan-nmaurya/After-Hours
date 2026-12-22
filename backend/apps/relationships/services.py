from dataclasses import dataclass
from typing import Iterable

from django.db import transaction

from apps.players.models import PlayerProfile
from apps.relationships.models import (
    PROHIBITED_ROMANTIC_RELATIONSHIPS,
    RECIPROCAL_DEFAULT,
    SENSITIVE_RELATIONSHIPS,
    ConfirmationState,
    PlayerRelationship,
    RelationshipType,
)


@dataclass(frozen=True)
class PairRelationResolution:
    label_a_to_b: str
    label_b_to_a: str
    all_labels: set[str]
    confirmation_state: str
    is_romantic_eligible: bool
    is_known: bool


def canonicalize_pair(
    player_a_id: str,
    player_b_id: str,
    label_a_to_b: str,
    label_b_to_a: str | None = None,
) -> tuple[str, str, str, str]:
    """Order pair canonically by UUID string so (A,B) and (B,A) share one row."""
    resolved_b_to_a = label_b_to_a or RECIPROCAL_DEFAULT.get(label_a_to_b, label_a_to_b)
    if str(player_a_id) <= str(player_b_id):
        return str(player_a_id), str(player_b_id), label_a_to_b, resolved_b_to_a
    return str(player_b_id), str(player_a_id), resolved_b_to_a, label_a_to_b


def upsert_relationships_bulk(owner, items: Iterable[dict]) -> list[PlayerRelationship]:
    item_list = list(items)
    player_ids = {str(i["player_a"]) for i in item_list} | {str(i["player_b"]) for i in item_list}
    owned_players = {
        str(p.id): p
        for p in PlayerProfile.objects.filter(owner=owner, id__in=player_ids)
    }

    results = []
    with transaction.atomic():
        for entry in item_list:
            pa = str(entry["player_a"])
            pb = str(entry["player_b"])
            if pa == pb:
                raise ValueError("Cannot create a relationship between a player and themselves.")
            if pa not in owned_players or pb not in owned_players:
                raise PermissionError("One or more players do not belong to this workspace.")

            label_ab = entry.get("label_a_to_b", RelationshipType.UNSPECIFIED)
            label_ba = entry.get("label_b_to_a")
            ca, cb, cl_ab, cl_ba = canonicalize_pair(pa, pb, label_ab, label_ba)

            confirmation_state = entry.get("confirmation_state")
            if not confirmation_state:
                confirmation_state = (
                    ConfirmationState.UNCONFIRMED
                    if cl_ab in SENSITIVE_RELATIONSHIPS or cl_ba in SENSITIVE_RELATIONSHIPS
                    else ConfirmationState.CONFIRMED
                )

            rel, _created = PlayerRelationship.objects.update_or_create(
                owner=owner,
                player_a_id=ca,
                player_b_id=cb,
                defaults={
                    "label_a_to_b": cl_ab,
                    "label_b_to_a": cl_ba,
                    "additional_labels": entry.get("additional_labels", []),
                    "confirmation_state": confirmation_state,
                    "visibility": entry.get("visibility", "group"),
                },
            )
            results.append(rel)
    return results


def resolve_pair_from_map(
    rel_map: dict[tuple[str, str], PlayerRelationship],
    source_id: str,
    target_id: str,
) -> PairRelationResolution:
    if str(source_id) <= str(target_id):
        rel = rel_map.get((str(source_id), str(target_id)))
        if not rel:
            return PairRelationResolution(
                label_a_to_b=RelationshipType.UNSPECIFIED,
                label_b_to_a=RelationshipType.UNSPECIFIED,
                all_labels={RelationshipType.UNSPECIFIED},
                confirmation_state=ConfirmationState.UNCONFIRMED,
                is_romantic_eligible=False,
                is_known=False,
            )
        ab, ba = rel.label_a_to_b, rel.label_b_to_a
    else:
        rel = rel_map.get((str(target_id), str(source_id)))
        if not rel:
            return PairRelationResolution(
                label_a_to_b=RelationshipType.UNSPECIFIED,
                label_b_to_a=RelationshipType.UNSPECIFIED,
                all_labels={RelationshipType.UNSPECIFIED},
                confirmation_state=ConfirmationState.UNCONFIRMED,
                is_romantic_eligible=False,
                is_known=False,
            )
        ab, ba = rel.label_b_to_a, rel.label_a_to_b

    all_labels = {ab, ba, *(str(x) for x in (rel.additional_labels or []))}
    has_prohibited = bool(all_labels & PROHIBITED_ROMANTIC_RELATIONSHIPS)
    has_romantic = bool(all_labels & SENSITIVE_RELATIONSHIPS)
    is_confirmed = rel.confirmation_state == ConfirmationState.CONFIRMED
    is_known = ab != RelationshipType.UNSPECIFIED and rel.confirmation_state != ConfirmationState.DECLINED

    # Unknown or unconfirmed sensitive labels fall back to universal-only
    if ab in SENSITIVE_RELATIONSHIPS and not is_confirmed:
        effective_labels = {RelationshipType.UNSPECIFIED}
        is_known = False
    else:
        effective_labels = all_labels

    return PairRelationResolution(
        label_a_to_b=ab,
        label_b_to_a=ba,
        all_labels=effective_labels,
        confirmation_state=rel.confirmation_state,
        is_romantic_eligible=has_romantic and is_confirmed and not has_prohibited,
        is_known=is_known,
    )


def extract_confirmed_couples(
    rel_map: dict[tuple[str, str], PlayerRelationship],
    players: list[PlayerProfile],
    *,
    require_adult_verified: bool = True,
) -> list[tuple[PlayerProfile, PlayerProfile]]:
    """Return disjoint confirmed romantic pairs; never cross partners or include family."""
    couples: list[tuple[PlayerProfile, PlayerProfile]] = []
    used_ids: set[str] = set()
    for i in range(len(players)):
        p1 = players[i]
        if str(p1.id) in used_ids:
            continue
        for j in range(i + 1, len(players)):
            p2 = players[j]
            if str(p2.id) in used_ids:
                continue
            if require_adult_verified and not (
                p1.age_band == "adult"
                and p1.adult_verified
                and p2.age_band == "adult"
                and p2.adult_verified
            ):
                continue
            res = resolve_pair_from_map(rel_map, str(p1.id), str(p2.id))
            if res.is_romantic_eligible:
                couples.append((p1, p2))
                used_ids.add(str(p1.id))
                used_ids.add(str(p2.id))
                break
    return couples


def extract_eligible_pairs_for_labels(
    rel_map: dict[tuple[str, str], PlayerRelationship],
    players: list[PlayerProfile],
    allowed_labels: set[str],
    prohibited_labels: set[str],
    *,
    require_romantic: bool = False,
) -> list[tuple[PlayerProfile, PlayerProfile, str | None]]:
    pairs: list[tuple[PlayerProfile, PlayerProfile, str | None]] = []
    for i in range(len(players)):
        for j in range(i + 1, len(players)):
            p1, p2 = players[i], players[j]
            res = resolve_pair_from_map(rel_map, str(p1.id), str(p2.id))
            if res.all_labels & prohibited_labels:
                continue
            if require_romantic and not res.is_romantic_eligible:
                continue
            if "any" in allowed_labels:
                if require_romantic and (res.all_labels & PROHIBITED_ROMANTIC_RELATIONSHIPS):
                    continue
                pairs.append((p1, p2, res.label_a_to_b if res.is_known else None))
            elif res.is_known and (res.all_labels & allowed_labels):
                if not (res.all_labels & (allowed_labels - SENSITIVE_RELATIONSHIPS)) and not res.is_romantic_eligible:
                    continue
                pairs.append((p1, p2, res.label_a_to_b))
    return pairs
