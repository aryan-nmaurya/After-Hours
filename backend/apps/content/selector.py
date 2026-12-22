"""Age-based maturity limits and the relationship lookup shared by retrieval and review tools."""

from __future__ import annotations

from apps.content.models import MaturityBucket
from apps.players.models import AgeBand, PlayerProfile
from apps.relationships.models import PlayerRelationship

MATURITY_ORDER = [MaturityBucket.NORMAL, MaturityBucket.TEEN, MaturityBucket.ADULT]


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


def cap_maturity(requested: str, players: list[PlayerProfile]) -> str:
    """The requested mode, lowered to what every participant's age allows."""
    if requested not in MATURITY_ORDER:
        return MaturityBucket.NORMAL
    return min(requested, compute_max_allowed_maturity(players), key=MATURITY_ORDER.index)


def allowed_maturity_buckets(session_mode: str) -> list[str]:
    if session_mode == MaturityBucket.NORMAL:
        return [MaturityBucket.NORMAL]
    if session_mode == MaturityBucket.TEEN:
        return [MaturityBucket.NORMAL, MaturityBucket.TEEN]
    if session_mode == MaturityBucket.ADULT:
        return [MaturityBucket.NORMAL, MaturityBucket.TEEN, MaturityBucket.ADULT]
    return [MaturityBucket.NORMAL]


def _build_relationship_map(owner, player_ids: list[str]) -> dict[tuple[str, str], PlayerRelationship]:
    rels = PlayerRelationship.objects.filter(
        owner=owner,
        player_a_id__in=player_ids,
        player_b_id__in=player_ids,
    )
    return {(str(r.player_a_id), str(r.player_b_id)): r for r in rels}
