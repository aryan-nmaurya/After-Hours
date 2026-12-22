import pytest
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.content.models import QuestionTemplate, ReviewStatus
from apps.game_sessions.services import apply_round_action, create_session_draft, start_session
from apps.intelligence.models import PlaytestFeedback
from apps.intelligence.taxonomy import MOOD_GAME_COMPATIBILITY, extract_opening_pattern
from apps.players.models import PlayerProfile
from apps.relationships.models import ConfirmationState, PlayerRelationship, RelationshipType


def test_taxonomy_and_mood_game_compatibility():
    assert "spicy" not in MOOD_GAME_COMPATIBILITY["friendship_test"]
    assert "reckless" in MOOD_GAME_COMPATIBILITY["truth_or_dare"]
    assert extract_opening_pattern("Who in this circle would sneak extra dessert?") == "who in this circle"


SIMULATION_SCENARIOS = [
    {
        "name": "friends_single_game_mix_moods_en",
        "maturity_mode": "teen",
        "games": ["truth_or_dare"],
        "rotation_mode": "single",
        "mood_mode": "mix",
        "moods": ["funny", "reckless", "savage", "chaotic"],
        "group_type": "friends_4",
    },
    {
        "name": "multi_couple_mixed_games_adult_english",
        "maturity_mode": "adult",
        "games": ["truth_or_dare", "never_have_i_ever", "most_likely_to", "would_you_rather"],
        "rotation_mode": "random",
        "mood_mode": "surprise",
        "moods": [],
        "group_type": "multi_couple_friends_6",
    },
    {
        "name": "family_normal_surprise_english",
        "maturity_mode": "normal",
        "games": ["truth_or_dare", "most_likely_to", "would_you_rather", "this_or_that"],
        "rotation_mode": "random",
        "mood_mode": "surprise",
        "moods": [],
        "group_type": "family_4",
    },
]


def _simulate_session(scenario: dict, max_rounds: int) -> tuple[list[str], list[str]]:
    """Play `max_rounds` rounds and return the template ids and moods presented."""
    owner = UserAccount.objects.create_user(display_name=f"SimHost_{scenario['name']}")
    if scenario["group_type"] == "multi_couple_friends_6":
        p1 = PlayerProfile.objects.create(owner=owner, display_name="Aarav", age=25)
        p2 = PlayerProfile.objects.create(owner=owner, display_name="Ananya", age=24)
        p3 = PlayerProfile.objects.create(owner=owner, display_name="Rohan", age=26)
        p4 = PlayerProfile.objects.create(owner=owner, display_name="Priya", age=24)
        p5 = PlayerProfile.objects.create(owner=owner, display_name="Sneha", age=25)
        p6 = PlayerProfile.objects.create(owner=owner, display_name="Karan", age=26)
        for a, b in ((p1, p2), (p3, p4)):
            PlayerRelationship.objects.create(
                owner=owner,
                player_a=a,
                player_b=b,
                label_a_to_b=RelationshipType.PARTNERS,
                label_b_to_a=RelationshipType.PARTNERS,
                confirmation_state=ConfirmationState.CONFIRMED,
            )
        PlayerRelationship.objects.create(
            owner=owner,
            player_a=p1,
            player_b=p3,
            label_a_to_b=RelationshipType.SIBLINGS,
            label_b_to_a=RelationshipType.SIBLINGS,
            confirmation_state=ConfirmationState.CONFIRMED,
        )
        profiles = [p1, p2, p3, p4, p5, p6]
    elif scenario["group_type"] == "family_4":
        p1 = PlayerProfile.objects.create(owner=owner, display_name="Mom", age=48)
        p2 = PlayerProfile.objects.create(owner=owner, display_name="Dad", age=50)
        p3 = PlayerProfile.objects.create(owner=owner, display_name="SiblingA", age=16)
        p4 = PlayerProfile.objects.create(owner=owner, display_name="SiblingB", age=14)
        PlayerRelationship.objects.create(
            owner=owner,
            player_a=p3,
            player_b=p4,
            label_a_to_b=RelationshipType.SIBLINGS,
            label_b_to_a=RelationshipType.SIBLINGS,
            confirmation_state=ConfirmationState.CONFIRMED,
        )
        profiles = [p1, p2, p3, p4]
    else:
        profiles = [
            PlayerProfile.objects.create(owner=owner, display_name=f"Friend{i}", age=17)
            for i in range(1, 5)
        ]

    sess = create_session_draft(
        owner,
        {
            "player_ids": [str(p.id) for p in profiles],
            "maturity_mode": scenario["maturity_mode"],
            "rotation_mode": scenario["rotation_mode"],
            "selected_games": scenario["games"],
            "mood_mode": scenario["mood_mode"],
            "selected_moods": scenario["moods"],
        },
    )
    start_session(sess)

    seen_tpls: list[str] = []
    moods_played: list[str] = []

    for step in range(max_rounds):
        sess.refresh_from_db()
        rnd = sess.rounds.order_by("-round_number").first()
        if rnd and rnd.game_slug == "truth_or_dare" and rnd.status == "SELECTING":
            choice = "truth" if step % 2 == 0 else "dare"
            sess = apply_round_action(
                sess,
                action_type="choose_kind",
                actor_id=str(rnd.active_player_id) if rnd.active_player_id else None,
                payload={"kind": choice},
                expected_revision=sess.state_revision,
                idempotency_key=f"sim-choose-{scenario['name']}-{max_rounds}-{step}",
            )
            sess.refresh_from_db()
            rnd = sess.rounds.order_by("-round_number").first()
        if rnd:
            if rnd.template_id:
                seen_tpls.append(str(rnd.template_id))
            m = rnd.rendered_payload.get("selected_mood")
            if m:
                moods_played.append(str(m))
        sess = apply_round_action(
            sess,
            action_type="skip",
            actor_id=None,
            payload={},
            expected_revision=sess.state_revision,
            idempotency_key=f"sim-{scenario['name']}-{max_rounds}-{step}",
        )

    return seen_tpls, moods_played


@pytest.mark.django_db
def test_session_simulator_verifies_30_round_variety():
    seed_pilot_database()
    for scenario in SIMULATION_SCENARIOS:
        seen_templates, moods_played = _simulate_session(scenario, 30)
        assert seen_templates, scenario["name"]
        assert len(seen_templates) == len(set(seen_templates)), scenario["name"]
        assert moods_played, scenario["name"]


@pytest.mark.django_db
def test_playtest_feedback_and_admin_quality_overview():
    seed_pilot_database()
    tmpl = QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED).first()
    assert tmpl is not None

    user = UserAccount.objects.create_user(display_name="Playtester")
    u_client = APIClient()
    u_client.force_authenticate(user=user)
    fb = u_client.post(
        "/api/v1/playtesting/feedback/",
        {
            "template_id": str(tmpl.id),
            "group_composition": "mixed_friends_couples",
            "entertaining_score": 9,
            "created_reaction": True,
            "matched_mood": True,
            "felt_repetitive": False,
            "natural_wording": True,
            "relationship_comfortable": True,
            "want_another_round": True,
            "would_recommend": True,
        },
        format="json",
    )
    assert fb.status_code == 201
    assert PlaytestFeedback.objects.filter(template=tmpl).count() == 1

    reviewer = UserAccount.objects.create_user(
        username="qa_rev@afterhours.test",
        email="qa_rev@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    r_client = APIClient()
    r_client.force_authenticate(user=reviewer)
    ov = r_client.get("/api/v1/admin/quality-overview/")
    assert ov.status_code == 200
    body = ov.json()
    assert "lifecycle_counts" in body
    assert "playtesting_summary" in body
    assert body["playtesting_summary"]["total_feedback"] == 1


@pytest.mark.django_db
def test_game_format_validation_and_database_english_constraint():
    from apps.content.models import QuestionLocalization
    from apps.content.retrieval import QuestionRetrievalEngine
    from apps.content.validators import validate_game_format

    ok_tot, _ = validate_game_format("this_or_that", "Midnight chai or rooftop rain?", ["Chai", "Rain"])
    assert ok_tot is True
    bad_tot, _ = validate_game_format("this_or_that", "Deliver a dramatic speech to your friend.", [])
    assert bad_tot is False

    bad_hs, _ = validate_game_format("hot_seat", "One player is the undercover spy tonight.", [])
    assert bad_hs is False
    bad_wao, _ = validate_game_format("wrong_answers_only", "What does Wi-Fi do?", [])
    assert bad_wao is False
    bad_fts, _ = validate_game_format("finish_the_sentence", "My favorite night was great.", [])
    assert bad_fts is False

    seed_pilot_database()
    from django.db import IntegrityError, transaction

    # Both old locales are rejected even when marked archived.
    first_tpl = QuestionTemplate.objects.filter(
        game_id="truth_or_dare", review_status=ReviewStatus.APPROVED, maturity_bucket="normal"
    ).first()
    assert first_tpl is not None
    for locale in ("hi", "hinglish"):
        with pytest.raises(IntegrityError), transaction.atomic():
            QuestionLocalization.objects.create(
                template=first_tpl, locale=locale, is_archived=True, prompt_text="Inactive text",
            )

    owner = UserAccount.objects.create_user(display_name="LangHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="P1", age=22)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="P2", age=22)
    p3 = PlayerProfile.objects.create(owner=owner, display_name="P3", age=22)
    sess = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id), str(p3.id)],
            "maturity_mode": "normal",
            "selected_games": ["truth_or_dare"],
        },
    )
    sess = start_session(sess)
    engine = QuestionRetrievalEngine(sess)
    picked = engine.select_next_prompt(game_id="truth_or_dare", active_player=p1)
    assert picked is not None
    assert "संग्रहित" not in picked.rendered_text
    assert picked.localization.is_archived is False
    assert picked.localization.locale == "en"

    # Confirm CoverageMatrixView excludes archived hi rows
    reviewer = UserAccount.objects.create_user(
        username="lang_rev@afterhours.test",
        email="lang_rev@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    r_client = APIClient()
    r_client.force_authenticate(user=reviewer)
    matrix = r_client.get("/api/v1/admin/coverage-matrix/")
    assert matrix.status_code == 200
    assert matrix.json()["targets"]["localized_total"] == 12000
    assert matrix.json()["targets"]["combined"]["localized_total"] == 15000
