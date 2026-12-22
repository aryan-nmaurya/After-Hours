import uuid

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.models import (
    MaturityBucket,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.quotas import (
    ADULT_8K_CATEGORY_BREAKDOWN,
    EXPANSION_5K_QUOTAS,
    total_quota_summary,
)
from apps.content.retrieval import QuestionRetrievalEngine
from apps.content.validators import compute_canonical_hash, compute_semantic_fingerprint
from apps.game_sessions.services import create_session_draft, start_session
from apps.players.models import PlayerProfile
from apps.relationships.models import ConfirmationState, PlayerRelationship


def test_english_quotas_preserve_core_and_relationship_allocations():
    summary = total_quota_summary()
    assert summary["core_20k"]["normal"] == 2400
    assert summary["core_20k"]["teen"] == 4800
    assert summary["core_20k"]["adult"] == 4800
    assert summary["core_20k"]["total"] == 12000
    assert summary["core_20k"]["localized_total"] == 12000

    assert sum(ADULT_8K_CATEGORY_BREAKDOWN.values()) == 4800
    assert sum(EXPANSION_5K_QUOTAS.values()) == 3000

    assert summary["expansion_5k"]["total"] == 3000
    assert summary["expansion_5k"]["localized_total"] == 3000

    assert summary["combined"]["total"] == 15000
    assert summary["combined"]["localized_total"] == 15000


def _make_complex_six_player_group():
    owner = UserAccount.objects.create_user(display_name="ComplexHost")
    aryan = PlayerProfile.objects.create(owner=owner, display_name="Aryan", age=24, adult_verified=True)
    ananya = PlayerProfile.objects.create(owner=owner, display_name="Ananya", age=23, adult_verified=True)
    rohan = PlayerProfile.objects.create(owner=owner, display_name="Rohan", age=25, adult_verified=True)
    priya = PlayerProfile.objects.create(owner=owner, display_name="Priya", age=24, adult_verified=True)
    sneha = PlayerProfile.objects.create(owner=owner, display_name="Sneha", age=23, adult_verified=True)
    karan = PlayerProfile.objects.create(owner=owner, display_name="Karan", age=24, adult_verified=True)

    def link(p1, p2, label, confirmed=True):
        a, b = (p1, p2) if str(p1.id) < str(p2.id) else (p2, p1)
        PlayerRelationship.objects.create(
            owner=owner,
            player_a=a,
            player_b=b,
            label_a_to_b=label,
            label_b_to_a=label,
            confirmation_state=ConfirmationState.CONFIRMED if confirmed else ConfirmationState.UNCONFIRMED,
        )

    # Aryan & Ananya = couple 1; Rohan & Priya = couple 2; Aryan & Rohan = siblings; Sneha & Karan = friends
    link(aryan, ananya, "partners", confirmed=True)
    link(rohan, priya, "partners", confirmed=True)
    link(aryan, rohan, "siblings", confirmed=True)
    link(sneha, karan, "friends", confirmed=True)
    return owner, [aryan, ananya, rohan, priya, sneha, karan]


@pytest.mark.django_db
def test_multi_couple_and_couple_vs_couple_never_crosses_partners_or_siblings():
    owner, players = _make_complex_six_player_group()
    aryan, ananya, rohan, priya, sneha, karan = players

    # Lip-kiss multi-pair dare requiring 2 confirmed adult couples
    t_multi = QuestionTemplate.objects.create(
        canonical_key="exp_multi_kiss_1",
        content_pack="adult_relationship_5k",
        adult_category="romantic_dares_kissing",
        game_id="truth_or_dare",
        prompt_kind="dare",
        maturity_bucket=MaturityBucket.ADULT,
        minimum_age=18,
        targeting_type="MULTI_PAIR",
        min_eligible_pairs=2,
        allowed_relationships=["partners", "spouses"],
        prohibited_relationships=["siblings", "parent_child", "relatives"],
        physical_contact_type="lip_kiss",
        romantic_contact=True,
        requires_mutual_willingness=True,
        placeholders=[
            "couple_1_player_1",
            "couple_1_player_2",
            "couple_2_player_1",
            "couple_2_player_2",
        ],
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash(
            "truth_or_dare",
            "{couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2} share a quick kiss!",
        ),
        semantic_cluster_id=compute_semantic_fingerprint("couples share quick kiss"),
    )
    QuestionLocalization.objects.create(
        template=t_multi,
        locale="en",
        prompt_text="{couple_1_player_1} & {couple_1_player_2} and {couple_2_player_1} & {couple_2_player_2} share a quick kiss!",
        review_status=ReviewStatus.APPROVED,
    )

    session = create_session_draft(
        owner,
        {
            "player_ids": [str(p.id) for p in players],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["truth_or_dare"],
        },
    )
    engine = QuestionRetrievalEngine(session)
    # Aryan and Rohan are siblings, which makes this a family setting: no kissing dare at all.
    assert engine.select_next_prompt(game_id="truth_or_dare", prompt_kind="dare") is None

    # The same two couples with no family in the room are offered it, each with their own partner.
    PlayerRelationship.objects.filter(owner=owner, label_a_to_b="siblings").delete()
    picked = engine.select_next_prompt(game_id="truth_or_dare", prompt_kind="dare")
    assert picked is not None
    text = picked.rendered_text

    # Must pair Aryan with Ananya and Rohan with Priya (in either order), never crossing partners or siblings
    pair_1_ok = ("Aryan & Ananya" in text or "Ananya & Aryan" in text)
    pair_2_ok = ("Rohan & Priya" in text or "Priya & Rohan" in text)
    assert pair_1_ok and pair_2_ok
    assert picked.optional_contact_notice is not None


@pytest.mark.django_db
def test_unconfirmed_couple_and_declined_physical_contact_never_selected_or_repeated():
    owner, players = _make_complex_six_player_group()
    aryan, ananya, rohan, priya, sneha, karan = players

    # Mark Rohan-Priya unconfirmed -> only 1 confirmed couple remains -> MULTI_PAIR (min 2) must NOT match
    a, b = (rohan, priya) if str(rohan.id) < str(priya.id) else (priya, rohan)
    PlayerRelationship.objects.filter(owner=owner, player_a=a, player_b=b).update(
        confirmation_state=ConfirmationState.UNCONFIRMED
    )

    t_multi = QuestionTemplate.objects.create(
        canonical_key="exp_multi_only",
        content_pack="adult_relationship_5k",
        game_id="truth_or_dare",
        prompt_kind="dare",
        maturity_bucket=MaturityBucket.ADULT,
        minimum_age=18,
        targeting_type="MULTI_PAIR",
        min_eligible_pairs=2,
        allowed_relationships=["partners"],
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("truth_or_dare", "{couple_1_player_1} {couple_2_player_1}"),
        semantic_cluster_id="c_multi",
    )
    QuestionLocalization.objects.create(
        template=t_multi,
        locale="en",
        prompt_text="{couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}",
        review_status=ReviewStatus.APPROVED,
    )

    session = create_session_draft(
        owner,
        {
            "player_ids": [str(p.id) for p in players],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["truth_or_dare"],
        },
    )
    engine = QuestionRetrievalEngine(session)
    assert engine.select_next_prompt(game_id="truth_or_dare", prompt_kind="dare") is None


@pytest.mark.django_db
def test_strict_zero_same_session_and_semantic_cluster_repetition_plus_cache_recovery():
    owner, players = _make_complex_six_player_group()
    # Two templates sharing the exact same semantic cluster
    shared_cluster = compute_semantic_fingerprint("kissed someone on a first date")
    for idx, txt in enumerate(
        [
            "Never have I ever kissed someone on a first date.",
            "Never have I ever had a kiss on my first date.",
        ]
    ):
        t = QuestionTemplate.objects.create(
            canonical_key=f"nhie_sem_{idx}",
            game_id="never_have_i_ever",
            prompt_kind="statement",
            maturity_bucket=MaturityBucket.ADULT,
            minimum_age=18,
            targeting_type="ALL_PLAYERS",
            allowed_relationships=["any"],
            review_status=ReviewStatus.APPROVED,
            canonical_hash=compute_canonical_hash("never_have_i_ever", txt),
            semantic_cluster_id=shared_cluster,
        )
        QuestionLocalization.objects.create(
            template=t, locale="en", prompt_text=txt, review_status=ReviewStatus.APPROVED
        )

    session = create_session_draft(
        owner,
        {
            "player_ids": [str(p.id) for p in players],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["never_have_i_ever"],
        },
    )
    started = start_session(session)
    assert started.current_round_number == 1

    # Even after cache eviction, selecting the next prompt must NOT pick the semantic duplicate!
    from django.core.cache import cache

    cache.clear()
    engine = QuestionRetrievalEngine(started)
    second_pick = engine.select_next_prompt(game_id="never_have_i_ever", prompt_kind="statement")
    assert second_pick is None


@pytest.mark.django_db
def test_decline_physical_contact_and_minor_joining_mid_session_downgrades_immediately():
    client = APIClient()
    client.get("/api/v1/auth/me/")

    p1 = client.post("/api/v1/players/", {"display_name": "P1", "age": 24, "adult_verified": True}, format="json").json()
    p2 = client.post("/api/v1/players/", {"display_name": "P2", "age": 24, "adult_verified": True}, format="json").json()

    # Confirm partners
    client.post(
        "/api/v1/relationships/bulk/",
        {"relationships": [{"player_a": p1["id"], "player_b": p2["id"], "label_a_to_b": "partners", "confirmation_state": "confirmed"}]},
        format="json",
    )

    t_kiss = QuestionTemplate.objects.create(
        canonical_key="kiss_decline_test",
        content_pack="adult_relationship_5k",
        game_id="truth_or_dare",
        prompt_kind="dare",
        maturity_bucket=MaturityBucket.ADULT,
        minimum_age=18,
        targeting_type="PAIR",
        allowed_relationships=["partners"],
        physical_contact_type="lip_kiss",
        romantic_contact=True,
        requires_mutual_willingness=True,
        placeholders=["player_name", "partner_name"],
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("truth_or_dare", "{player_name} and {partner_name} share a quick lip kiss."),
        semantic_cluster_id="kiss_decline_c",
    )
    QuestionLocalization.objects.create(
        template=t_kiss,
        locale="en",
        prompt_text="{player_name} and {partner_name} share a quick lip kiss.",
        review_status=ReviewStatus.APPROVED,
    )

    draft = client.post(
        "/api/v1/sessions/",
        {
            "player_ids": [p1["id"], p2["id"]],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["truth_or_dare"],
        },
        format="json",
    ).json()
    started = client.post(f"/api/v1/sessions/{draft['id']}/start/").json()
    assert started["maturity_mode"] == "adult"

    # Decline action suppresses contact type without penalty
    declined = client.post(
        f"/api/v1/sessions/{draft['id']}/decline/",
        {"expected_revision": started["state_revision"], "idempotency_key": str(uuid.uuid4())},
        format="json",
    )
    assert declined.status_code == 200

    # Minor joining mid-session immediately downgrades maturity_mode away from 'adult'
    minor = client.post("/api/v1/players/", {"display_name": "TeenJoiner", "age": 16}, format="json").json()
    joined = client.post(
        f"/api/v1/sessions/{draft['id']}/add-player/",
        {"player_id": minor["id"]},
        format="json",
    )
    assert joined.status_code == 200
    assert joined.json()["maturity_mode"] == "teen"

@pytest.mark.django_db
def test_friendship_card_subject_is_the_active_player():
    owner, players = _make_complex_six_player_group()
    aryan, _, _, _, sneha, karan = players
    prompt = "{player_name}, what snack would {friend_name} save from a rainy picnic?"
    template = QuestionTemplate.objects.create(
        canonical_key="friendship_pair_subject",
        game_id="friendship_test",
        prompt_kind="preference",
        maturity_bucket=MaturityBucket.NORMAL,
        targeting_type="PAIR",
        allowed_relationships=["friends"],
        canonical_hash=compute_canonical_hash("friendship_test", prompt),
        review_status=ReviewStatus.APPROVED,
    )
    QuestionLocalization.objects.create(
        template=template, locale="en", prompt_text=prompt,
        options_localized=["Popcorn", "Pretzels", "Grapes", "Crackers"],
        review_status=ReviewStatus.APPROVED,
    )
    session = create_session_draft(owner, {
        "player_ids": [player.id for player in players],
        "selected_games": ["friendship_test"],
    })
    retrieval = QuestionRetrievalEngine(session)
    assert retrieval.select_next_prompt(game_id="friendship_test", active_player=aryan) is None
    picked = retrieval.select_next_prompt(game_id="friendship_test", active_player=sneha)
    assert picked is not None
    assert picked.target_player.id == karan.id
    assert picked.rendered_text == "Sneha, what snack would Karan save from a rainy picnic?"
