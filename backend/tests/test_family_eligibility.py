"""Romantic, flirtatious and contact cards must never reach a family, whatever their metadata says."""

import pytest

from apps.accounts.models import UserAccount
from apps.content.eligibility import room_has_family
from apps.content.models import MaturityBucket, QuestionLocalization, QuestionTemplate, ReviewStatus
from apps.content.retrieval import QuestionRetrievalEngine
from apps.content.selector import _build_relationship_map
from apps.content.validators import compute_canonical_hash, compute_semantic_fingerprint
from apps.game_sessions.services import create_session_draft
from apps.players.models import PlayerProfile
from apps.relationships.models import ConfirmationState, PlayerRelationship

# Each case is sensitive for exactly one reason and, like the leaked cards, lists no excluded relationships.
SENSITIVE = {
    "romantic_mood": {"primary_mood": "romantic", "mood_tags": ["romantic"]},
    "spicy_mood": {"primary_mood": "spicy", "mood_tags": ["spicy"]},
    "secondary_spicy_tag": {"mood_tags": ["funny", "spicy"]},
    "flirting_category": {"adult_category": "romantic_flirting"},
    "dating_category": {"adult_category": "dating_experiences"},
    "relationship_pack": {"content_pack": "adult_relationship_5k", "adult_category": "romantic_memories"},
    "romantic_contact": {"romantic_contact": True},
    "physical_contact": {"physical_contact_type": "forehead_cheek_kiss", "requires_mutual_willingness": True},
    "kiss_wording": {"text": "Never have I ever kissed someone and told a friend straight away."},
    "first_date_wording": {"text": "Never have I ever talked about one pet for a whole first date."},
}


def make_card(key="card", **overrides):
    text = overrides.pop("text", f"Never have I ever rehearsed a speech to a kettle ({key}).")
    fields = {
        "canonical_key": key, "game_id": "never_have_i_ever", "prompt_kind": "statement",
        "maturity_bucket": MaturityBucket.ADULT, "minimum_age": 18, "targeting_type": "ALL_PLAYERS",
        "allowed_relationships": ["any"], "prohibited_relationships": [], "primary_mood": "funny",
        "mood_tags": ["funny"], "review_status": ReviewStatus.APPROVED,
        "canonical_hash": compute_canonical_hash("never_have_i_ever", text + key),
        "semantic_cluster_id": compute_semantic_fingerprint(text + key),
    }
    fields.update(overrides)
    template = QuestionTemplate.objects.create(**fields)
    QuestionLocalization.objects.create(
        template=template, locale="en", prompt_text=text, review_status=ReviewStatus.APPROVED,
    )
    return template


def make_group(*labels_between_first_two, ages=(46, 21, 30)):
    owner = UserAccount.objects.create_user(display_name="Host")
    players = [
        PlayerProfile.objects.create(owner=owner, display_name=f"P{i}", age=age, adult_verified=age >= 18)
        for i, age in enumerate(ages)
    ]
    for label in labels_between_first_two:
        a, b = sorted(players[:2], key=lambda p: str(p.id))
        PlayerRelationship.objects.create(
            owner=owner, player_a=a, player_b=b, label_a_to_b=label, label_b_to_a=label,
            confirmation_state=ConfirmationState.CONFIRMED,
        )
    return owner, players


def engine_pick(owner, players, mode="adult", active=0):
    session = create_session_draft(owner, {
        "player_ids": [str(p.id) for p in players], "maturity_mode": mode, "locale": "en",
        "selected_games": ["never_have_i_ever"], "mood_mode": "surprise",  # relationship rules, whatever the mood
    })
    return QuestionRetrievalEngine(session).select_next_prompt(
        game_id="never_have_i_ever", active_player=players[active],
    )


@pytest.mark.django_db
@pytest.mark.parametrize("family", ["parent_child", "siblings", "relatives"])
@pytest.mark.parametrize("case", sorted(SENSITIVE))
def test_sensitive_group_card_is_never_served_to_a_room_with_family(case, family):
    make_card(**SENSITIVE[case])
    owner, players = make_group(family)
    assert engine_pick(owner, players) is None


@pytest.mark.django_db
@pytest.mark.parametrize("case", sorted(SENSITIVE))
def test_sensitive_group_card_is_still_served_to_friends(case):
    make_card(**SENSITIVE[case])
    owner, players = make_group("friends")
    assert engine_pick(owner, players) is not None


@pytest.mark.django_db
def test_ordinary_card_is_still_served_to_a_family():
    make_card()
    owner, players = make_group("parent_child")
    assert engine_pick(owner, players) is not None


@pytest.mark.django_db
def test_teen_romantic_card_is_never_served_to_siblings():
    make_card(maturity_bucket=MaturityBucket.TEEN, minimum_age=13, primary_mood="romantic", mood_tags=["romantic"])
    owner, players = make_group("siblings", ages=(15, 14, 16))
    assert engine_pick(owner, players, mode="teen") is None


@pytest.mark.django_db
def test_sensitive_pair_card_never_targets_a_family_member():
    make_card(
        targeting_type="PAIR", targeting_roles="pair", placeholders=["target_name"],
        primary_mood="spicy", mood_tags=["spicy"],
        text="Never have I ever tried to make {target_name} blush on purpose.",
    )
    owner, players = make_group("parent_child", ages=(46, 21))
    assert engine_pick(owner, players) is None


def add_relationship(owner, a, b, label):
    first, second = sorted([a, b], key=lambda p: str(p.id))
    PlayerRelationship.objects.create(
        owner=owner, player_a=first, player_b=second, label_a_to_b=label, label_b_to_a=label,
        confirmation_state=ConfirmationState.CONFIRMED,
    )


def couple_card(key="couple", **overrides):
    fields = {
        "targeting_type": "PAIR", "targeting_roles": "pair", "placeholders": ["target_name"],
        "allowed_relationships": ["partners", "spouses"], "primary_mood": "romantic",
        "mood_tags": ["romantic"], "intensity": 2,
        "text": "Never have I ever saved a ticket from a day out with {target_name}.",
    }
    fields.update(overrides)
    return make_card(key, **fields)


INTIMATE = {
    "spicy": {"primary_mood": "spicy", "mood_tags": ["spicy"]},
    "high_intensity": {"intensity": 4},
    "kiss": {"physical_contact_type": "lip_kiss", "requires_mutual_willingness": True, "romantic_contact": True},
    "hug": {"physical_contact_type": "hug", "requires_mutual_willingness": True},
}


@pytest.mark.django_db
def test_mild_couple_question_is_allowed_for_the_couple_with_a_relative_present():
    couple_card()
    owner, players = make_group("partners", ages=(28, 27, 55))
    add_relationship(owner, players[2], players[0], "parent_child")
    picked = engine_pick(owner, players)
    assert picked is not None
    assert "P1" in picked.rendered_text


@pytest.mark.django_db
@pytest.mark.parametrize("case", sorted(INTIMATE))
def test_intimate_couple_card_is_withheld_in_a_family_setting(case):
    couple_card(**INTIMATE[case])
    owner, players = make_group("partners", ages=(28, 27, 55))
    add_relationship(owner, players[2], players[0], "parent_child")
    assert engine_pick(owner, players) is None


@pytest.mark.django_db
@pytest.mark.parametrize("case", sorted(INTIMATE))
def test_intimate_couple_card_is_allowed_in_a_mixed_adult_group(case):
    couple_card(**INTIMATE[case])
    owner, players = make_group("partners", ages=(28, 27, 30))
    add_relationship(owner, players[0], players[2], "friends")
    picked = engine_pick(owner, players)
    assert picked is not None
    assert "P1" in picked.rendered_text


@pytest.mark.django_db
def test_kiss_card_is_never_offered_to_two_people_who_are_not_a_couple():
    couple_card(allowed_relationships=["friends", "partners"], **INTIMATE["kiss"])
    owner, players = make_group("friends", ages=(28, 27))
    assert engine_pick(owner, players) is None


@pytest.mark.django_db
def test_family_pair_stored_in_reverse_order_still_counts():
    """Rows written before pairs were kept in a fixed order must not switch family protection off."""
    owner = UserAccount.objects.create_user(display_name="Reverse")
    pair = sorted(
        (PlayerProfile.objects.create(owner=owner, display_name=f"R{i}", age=30) for i in range(2)),
        key=lambda p: str(p.id),
    )
    PlayerRelationship.objects.create(
        owner=owner, player_a=pair[1], player_b=pair[0], label_a_to_b="siblings", label_b_to_a="siblings",
        confirmation_state=ConfirmationState.CONFIRMED,
    )
    ids = [str(p.id) for p in pair]
    assert room_has_family(_build_relationship_map(owner, ids), ids)
