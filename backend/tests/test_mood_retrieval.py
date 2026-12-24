"""The chosen mood is a promise: only those moods are dealt, from the whole library, with nothing swapped in."""

import random
import uuid

import pytest

from apps.accounts.models import UserAccount
from apps.content.models import QuestionLocalization, QuestionTemplate, ReviewStatus
from apps.content.retrieval import QuestionRetrievalEngine
from apps.game_sessions.services import DomainRuleError, create_session_draft, start_session
from apps.players.models import PlayerProfile

pytestmark = pytest.mark.django_db


def card(mood, game="never_have_i_ever", **fields):
    key = fields.pop("canonical_key", f"m_{uuid.uuid4().hex[:16]}")
    template = QuestionTemplate.objects.create(
        canonical_key=key, game_id=game, prompt_kind="statement" if game == "never_have_i_ever" else "nomination",
        maturity_bucket="normal", primary_mood=mood, mood_tags=[mood], allowed_relationships=["any"],
        canonical_hash=key, review_status=ReviewStatus.APPROVED, targeting_type="ALL_PLAYERS", **fields)
    QuestionLocalization.objects.create(template=template, locale="en", prompt_text=f"Never have I ever {key}.",
                                        review_status=ReviewStatus.APPROVED)
    return template


def session(games=("never_have_i_ever",), mode="normal", age=30, **options):
    owner = UserAccount.objects.create_user(display_name=f"Host{uuid.uuid4().hex[:6]}")
    players = [PlayerProfile.objects.create(owner=owner, display_name=f"P{i}", age=age, adult_verified=age >= 18)
               for i in range(3)]
    return create_session_draft(owner, {"player_ids": [str(p.id) for p in players], "maturity_mode": mode,
                                        "selected_games": list(games), **options})


def draw(sess, game="never_have_i_ever", times=30):
    engine = QuestionRetrievalEngine(sess)
    rng = random.Random(7)
    return [engine.select_next_prompt(game_id=game, rng=rng) for _ in range(times)]


def test_single_mood_deals_only_that_mood():
    for _ in range(4):
        card("funny")
        card("deep")
    drawn = draw(session(mood_mode="single", selected_moods=["deep"]))
    assert {p.template.primary_mood for p in drawn} == {"deep"}
    assert {p.selected_mood for p in drawn} == {"deep"}


def test_mix_deals_only_the_chosen_moods():
    for mood in ("funny", "deep", "savage", "nostalgic"):
        for _ in range(3):
            card(mood)
    drawn = draw(session(mood_mode="mix", selected_moods=["deep", "savage"]), times=60)
    assert {p.template.primary_mood for p in drawn} == {"deep", "savage"}


def test_surprise_reaches_every_allowed_mood():
    for mood in ("funny", "deep", "savage", "nostalgic", "spicy"):
        card(mood)
    drawn = draw(session(mood_mode="surprise"), times=80)
    assert {p.template.primary_mood for p in drawn} == {"funny", "deep", "savage", "nostalgic"}  # never spicy here


def test_the_whole_library_is_searched_not_a_first_slice():
    for _ in range(520):
        card("funny")
    wanted = card("deep", id=uuid.UUID("ffffffff-ffff-4fff-bfff-ffffffffffff"), exposure_count=99)
    picked = draw(session(mood_mode="single", selected_moods=["deep"]), times=1)[0]
    assert picked.template.id == wanted.id


def test_an_empty_mood_is_never_replaced_by_another():
    card("funny")
    assert draw(session(mood_mode="single", selected_moods=["deep"]), times=1) == [None]


def test_single_game_says_what_ran_out():
    card("funny")
    sess = start_session(session(mood_mode="single", selected_moods=["deep"]))
    prompt = sess.rounds.get().public_state["prompt"]["prompt_text"]
    assert "Deep" in prompt and "Change the mood" in prompt


@pytest.mark.parametrize("rotation", ["sequential", "random", "weighted"])
def test_mixed_rotation_passes_over_a_game_without_the_mood(rotation):
    card("funny")  # never_have_i_ever has nothing deep
    card("deep", game="most_likely_to")
    sess = start_session(session(games=("never_have_i_ever", "most_likely_to"), rotation_mode=rotation,
                                 mood_mode="single", selected_moods=["deep"]))
    assert sess.rounds.get().game_slug == "most_likely_to"


def test_adult_only_mood_is_refused_for_teenagers_instead_of_swapped():
    with pytest.raises(DomainRuleError, match="adults only"):
        session(mode="teen", age=15, mood_mode="single", selected_moods=["spicy"])
