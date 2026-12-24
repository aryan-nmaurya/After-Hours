import random

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.content.mood_engine import MoodOrchestrationEngine
from apps.content.quotas import MOOD_TAGS
from apps.content.validators import screen_template_content
from apps.game_sessions.serializers import GameSessionSnapshotSerializer
from apps.game_sessions.services import apply_round_action, create_session_draft, start_session
from apps.history.models import QuestionExposure
from apps.players.models import PlayerProfile
from apps.relationships.models import ConfirmationState, PlayerRelationship, RelationshipType

EXPECTED_13_MOODS = {
    "funny",
    "reckless",
    "savage",
    "romantic",
    "spicy",
    "awkward",
    "deep",
    "chaotic",
    "competitive",
    "wholesome",
    "nostalgic",
    "icebreaker",
    "mysterious",
}


def test_mood_catalogue_has_all_13_moods():
    assert EXPECTED_13_MOODS.issubset(set(MOOD_TAGS))


def test_mood_orchestration_wave_intensity_and_cooldown():
    engine = MoodOrchestrationEngine()
    rng1 = random.Random("seed-42")
    rng2 = random.Random("seed-42")

    plan1 = engine.plan_next_round(
        mood_mode="mix",
        selected_moods=["funny", "reckless", "savage", "romantic", "deep"],
        maturity_mode="adult",
        round_number=3,
        recent_moods=["funny", "funny"],
        recent_intensities=[1, 2],
        has_couples=True,
        max_intensity=5,
        eligible_mood_counts={"funny": 5, "reckless": 5, "savage": 5, "romantic": 5, "deep": 5},
        rng=rng1,
    )
    plan2 = engine.plan_next_round(
        mood_mode="mix",
        selected_moods=["funny", "reckless", "savage", "romantic", "deep"],
        maturity_mode="adult",
        round_number=3,
        recent_moods=["funny", "funny"],
        recent_intensities=[1, 2],
        has_couples=True,
        max_intensity=5,
        eligible_mood_counts={"funny": 5, "reckless": 5, "savage": 5, "romantic": 5, "deep": 5},
        rng=rng2,
    )
    # Seeded determinism
    assert plan1 == plan2
    # Cooldown penalizes repeating "funny" a 3rd time when other eligible moods exist
    assert plan1.mood != "funny"
    assert 1 <= plan1.target_intensity <= 5

    # Non-linear wave intensity curve varies up and down across rounds (never strictly linear 1..5)
    intensities = [
        engine.target_intensity_for_round(
            round_number=r,
            mood="reckless" if r % 2 else "wholesome",
            maturity_mode="adult",
            recent_intensities=[1, 2] if r == 3 else [],
            rng=random.Random(f"curve-{r}"),
        )
        for r in range(1, 11)
    ]
    assert max(intensities) >= 3
    assert len(set(intensities)) >= 2

    # Normal and Teen caps must never be exceeded
    for r in range(1, 12):
        assert (
            engine.target_intensity_for_round(
                round_number=r,
                mood="reckless",
                maturity_mode="normal",
                recent_intensities=[],
                rng=random.Random(f"norm-{r}"),
            )
            <= 2
        )
        assert (
            engine.target_intensity_for_round(
                round_number=r,
                mood="spicy",
                maturity_mode="teen",
                recent_intensities=[],
                rng=random.Random(f"teen-{r}"),
            )
            <= 3
        )


def test_surprise_mode_filters_spicy_in_non_adult_sessions():
    engine = MoodOrchestrationEngine()
    for r in range(1, 25):
        plan = engine.plan_next_round(
            mood_mode="surprise",
            selected_moods=[],
            maturity_mode="teen",
            round_number=r,
            recent_moods=[],
            recent_intensities=[],
            has_couples=False,
            max_intensity=3,
            eligible_mood_counts={m: 4 for m in EXPECTED_13_MOODS},
            rng=random.Random(f"teen-surprise-{r}"),
        )
        assert plan.mood != "spicy"
        assert plan.target_intensity <= 3


def test_safety_screener_blocks_dangerous_reckless_and_abusive_savage():
    bad_reckless = screen_template_content(
        "Drink two shots and jump off the balcony roof onto the grass.",
        maturity_bucket="adult",
        mood_tags=["reckless"],
    )
    assert not bad_reckless.passed

    bad_savage = screen_template_content(
        "Tell the group why you despise your stupid worthless friend forever.",
        maturity_bucket="adult",
        mood_tags=["savage"],
    )
    assert not bad_savage.passed

    good_reckless = screen_template_content(
        "Deliver an over-the-top soap opera love confession to a houseplant in the room.",
        maturity_bucket="normal",
        mood_tags=["reckless", "funny"],
    )
    assert good_reckless.passed


@pytest.mark.django_db
@pytest.mark.parametrize(
    "games,mood_mode,moods",
    [
        (["truth_or_dare"], "single", ["funny"]),
        (["truth_or_dare"], "mix", ["funny", "reckless", "savage"]),
        (["truth_or_dare"], "surprise", []),
        (["truth_or_dare", "never_have_i_ever", "most_likely_to"], "single", ["chaotic"]),
        (["truth_or_dare", "never_have_i_ever", "would_you_rather"], "mix", ["funny", "romantic", "deep"]),
        (["truth_or_dare", "most_likely_to", "would_you_rather"], "surprise", []),
    ],
)
def test_all_six_game_and_mood_combinations_with_zero_repeats(games, mood_mode, moods):
    seed_pilot_database()
    owner = UserAccount.objects.create_user(display_name="MoodHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="Aarav", age=25)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="Meera", age=24)
    p3 = PlayerProfile.objects.create(owner=owner, display_name="Kabir", age=26)
    PlayerRelationship.objects.create(
        owner=owner,
        player_a=p1,
        player_b=p2,
        label_a_to_b=RelationshipType.PARTNERS,
        label_b_to_a=RelationshipType.PARTNERS,
        confirmation_state=ConfirmationState.CONFIRMED,
    )

    sess = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id), str(p3.id)],
            "maturity_mode": "adult",
            "locale": "en",
            "rotation_mode": "single" if len(games) == 1 else "random",
            "selected_games": games,
            "mood_mode": mood_mode,
            "selected_moods": moods,
        },
    )
    start_session(sess)

    seen_tpls = set()
    # Snapshot must never expose future/upcoming mood plan
    snap = GameSessionSnapshotSerializer(sess).data
    assert "upcoming_moods" not in snap
    assert "planned_mood_sequence" not in snap

    for idx in range(5):
        sess.refresh_from_db()
        rnd = sess.rounds.order_by("-round_number").first()
        assert rnd is not None
        if rnd.template_id:
            assert rnd.template_id not in seen_tpls
            seen_tpls.add(rnd.template_id)
        sess = apply_round_action(
            sess,
            action_type="skip",
            actor_id=None,
            payload={},
            expected_revision=sess.state_revision,
            idempotency_key=f"mood-combo-{idx}",
        )


@pytest.mark.django_db
def test_mid_session_mood_adjustment_preserves_exposure_history():
    seed_pilot_database()
    owner = UserAccount.objects.create_user(display_name="MidMoodHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="P1", age=24)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="P2", age=24)
    sess = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["truth_or_dare", "never_have_i_ever"],
            "mood_mode": "mix",
            "selected_moods": ["funny", "savage", "reckless"],
        },
    )
    sess = start_session(sess)
    first = sess.rounds.get()
    if first.game_slug == "truth_or_dare":
        # No card is used up until the player has chosen.
        assert not QuestionExposure.objects.filter(session=sess).exists()
        sess = apply_round_action(
            sess,
            action_type="choose_kind",
            actor_id=str(first.active_player_id),
            payload={"kind": "truth"},
            expected_revision=sess.state_revision,
            idempotency_key="mid-mood-choose",
        )
    exposures_before = QuestionExposure.objects.filter(session=sess).count()
    assert exposures_before >= 1

    client = APIClient()
    client.force_authenticate(user=owner)
    resp = client.post(
        f"/api/v1/sessions/{sess.id}/moods/",
        {"mood_mode": "mix", "selected_moods": ["funny", "wholesome"]},
        format="json",
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["mood_mode"] == "mix"
    assert set(body["selected_moods"]) == {"funny", "wholesome"}
    # Exposure history is strictly preserved
    assert QuestionExposure.objects.filter(session=sess).count() == exposures_before

@pytest.mark.django_db
def test_retrieval_replays_a_seed_diversifies_across_seeds_and_recovers():
    from apps.content.models import QuestionLocalization, QuestionTemplate, ReviewStatus
    from apps.content.retrieval import QuestionRetrievalEngine

    owner = UserAccount.objects.create_user(display_name="Verification table")
    players = [
        PlayerProfile.objects.create(owner=owner, display_name=f"Seat {n}", age=25, adult_verified=True)
        for n in range(4)
    ]
    low_cards = set()
    for n in range(12):
        mild = n < 6
        card = QuestionTemplate.objects.create(
            canonical_key=f"verification_card_{n}", canonical_hash=f"verification_hash_{n}",
            game_id="hot_seat", prompt_kind="hot_seat", maturity_bucket="adult", minimum_age=18,
            review_status=ReviewStatus.APPROVED, primary_mood="wholesome" if mild else "deep",
            intensity=2 if mild else 5, semantic_cluster_id=f"verification_cluster_{n}",
        )
        QuestionLocalization.objects.create(
            template=card, locale="en", prompt_text=f"Fixture card {n} for the current spotlight player.",
            review_status=ReviewStatus.APPROVED,
        )
        if mild:
            low_cards.add(card.id)
    session = create_session_draft(owner, {
        "player_ids": [p.id for p in players], "maturity_mode": "adult",
        "selected_games": ["hot_seat"], "mood_mode": "mix", "selected_moods": ["deep", "wholesome"],
    })
    session.recent_moods = ["deep"]
    session.recent_intensities = [5]
    retrieval = QuestionRetrievalEngine(session)

    def draw(seed):
        return retrieval.select_next_prompt(game_id="hot_seat", active_player=players[0], rng=random.Random(seed))

    samples = [draw(seed) for seed in range(24)]
    assert samples[0].template.id == draw(0).template.id
    assert {card.selected_mood for card in samples} == {"wholesome"}
    assert {card.template.id for card in samples} <= low_cards
    assert len({card.template.id for card in samples}) >= 3
    retrieval.record_exposure(samples[0], active_player=players[0])
    assert draw(0).template.id != samples[0].template.id

    session = start_session(session)
    for _ in range(11):
        session = apply_round_action(
            session, action_type="skip", actor_id=None, payload={},
            expected_revision=session.state_revision, idempotency_key=None,
        )
    assert session.current_round_number == 12
    assert set(session.players.values_list("turn_count", flat=True)) == {3}
    used = list(session.rounds.exclude(template_id=None).values_list("template_id", flat=True))
    assert len(used) == len(set(used))
