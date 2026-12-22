import pytest

from apps.intelligence.agent_authoring import (
    AuthoredTemplateRecord,
    _validate_record_deterministically,
)


def _base_record(**overrides):
    data = {
        "canonical_key": "ag5_test_001",
        "content_pack": "adult_relationship_5k",
        "adult_category": "romantic_dares_kissing",
        "game_id": "truth_or_dare",
        "prompt_kind": "dare",
        "maturity_bucket": "adult",
        "targeting_type": "PAIR",
        "min_eligible_pairs": 1,
        "allowed_relationships": ["partners", "spouses"],
        "prohibited_relationships": ["siblings", "parent_child", "child_parent", "relatives"],
        "physical_contact_type": "lip_kiss",
        "romantic_contact": True,
        "requires_mutual_willingness": True,
        "primary_mood": "spicy",
        "mood_tags": ["spicy", "romantic"],
        "intensity": 5,
        "concept_family": "test_kiss",
        "localizations": {
            "en": "Optional — skip anytime: {player_name} and {target_name}, if both want, share a bold lip kiss."
        },
        "options": {"en": []},
    }
    data.update(overrides)
    return AuthoredTemplateRecord.model_validate(data)


def test_stage5_import_enforces_family_prohibitions_on_adult_5k():
    bad = _base_record(prohibited_relationships=[])
    errs = _validate_record_deterministically(bad)
    assert any("prohibited_relationships" in e for e in errs)

    bad_any = _base_record(allowed_relationships=["any"])
    errs_any = _validate_record_deterministically(bad_any)
    assert any("allowed_relationships" in e for e in errs_any)


def test_stage5_import_enforces_lip_kiss_intensity_and_no_countdown():
    bad_int = _base_record(intensity=4)
    errs_int = _validate_record_deterministically(bad_int)
    assert any("lip_kiss" in e and "5" in e for e in errs_int)

    bad_cd = _base_record(
        localizations={
            "en": "Optional — skip anytime: on the count of three, {player_name} and {target_name} share a lip kiss if both want."
        }
    )
    errs_cd = _validate_record_deterministically(bad_cd)
    assert any("countdown" in e.lower() for e in errs_cd)

    good = _base_record()
    assert _validate_record_deterministically(good) == []


def test_stage5_import_enforces_five_second_timer_and_normal_intensity():
    bad_5s = _base_record(
        canonical_key="ag5_test_002",
        content_pack="core_20k",
        adult_category="",
        game_id="five_second_rule",
        prompt_kind="five_second",
        maturity_bucket="normal",
        targeting_type="INDIVIDUAL",
        min_eligible_pairs=0,
        allowed_relationships=["any"],
        prohibited_relationships=[],
        physical_contact_type="none",
        romantic_contact=False,
        requires_mutual_willingness=False,
        primary_mood="funny",
        mood_tags=["funny"],
        intensity=1,
        timer_hint_seconds=None,
        localizations={"en": "In 5s, name 3 ridiculous excuses for missing the school bus."},
    )
    errs = _validate_record_deterministically(bad_5s)
    assert any("timer_hint_seconds" in e for e in errs)

    bad_normal_i = _base_record(
        canonical_key="ag5_test_003",
        content_pack="core_20k",
        adult_category="",
        maturity_bucket="normal",
        targeting_type="INDIVIDUAL",
        min_eligible_pairs=0,
        allowed_relationships=["any"],
        prohibited_relationships=[],
        physical_contact_type="none",
        romantic_contact=False,
        requires_mutual_willingness=False,
        primary_mood="funny",
        mood_tags=["funny"],
        intensity=3,
        localizations={"en": "Tell the room the funniest harmless mistake you made this week."},
    )
    errs_i = _validate_record_deterministically(bad_normal_i)
    assert any("intensity" in e.lower() for e in errs_i)


@pytest.mark.parametrize("text", [
    "Would you rather hand over your phone camera roll or read your Notes app aloud?",
    "Play the very last voice note you sent to a close friend out loud.",
    "Show the group your last ten search queries.",
    "Hand your unlocked home screen to {target_name} for 15 seconds.",
])
def test_cards_that_expose_a_players_phone_are_blocked(text):
    from apps.content.validators import asks_for_private_phone_content

    assert asks_for_private_phone_content(text)


@pytest.mark.parametrize("text", [
    "Never have I ever read a message from the lock screen so it would not show as seen.",
    "Make up a dramatic apology for a voice note that was only wind noise.",
    "Read out an imaginary first DM with full confidence.",
    "What is the most useless app on your phone?",
    "Who is most likely to record a seven-minute voice memo about a tiny story?",
    "The moment I hear the voicemail beep, my brain forgets ___.",
    "Which app takes an embarrassing share of your screen time?",
    "Give a dramatic award apology speech for sending a voice note that was only wind.",
])
def test_cards_that_only_talk_about_phones_are_allowed(text):
    from apps.content.validators import asks_for_private_phone_content

    assert not asks_for_private_phone_content(text)


@pytest.mark.parametrize("game,text,options", [
    ("would_you_rather", "Which ends faster: your patience or your phone battery?", ["Patience", "Battery"]),
    ("never_have_i_ever", "Tell us about a time you got lost.", []),
    ("five_second_rule", "List some fruit quickly.", []),
    ("finish_the_sentence", "My favourite night was great.", []),
    ("wrong_answers_only", "What does Wi-Fi do?", []),
    ("most_likely_to", "Tell us the last thing you lost.", []),
    ("two_truths_and_a_lie", "Talk about your first job.", []),
    ("this_or_that", "Tea is the best drink.", []),
])
def test_cards_that_do_not_follow_their_game_are_reported(game, text, options):
    from apps.content.validators import game_shape_problem

    assert game_shape_problem(game, text, options)


@pytest.mark.parametrize("game,text,options", [
    ("would_you_rather", "Would you rather sing or dance?", ["Sing", "Dance"]),
    ("never_have_i_ever", "Never have I ever got on the wrong bus.", []),
    ("five_second_rule", "In 5 seconds, name 3 loud foods.", []),
    ("finish_the_sentence", "Finish this: 'I always cry when ___.'", []),
    ("wrong_answers_only", "Optional: wrong answers only, why do cats knock things over?", []),
    ("most_likely_to", "Who gives advice they never follow?", []),
    ("two_truths_and_a_lie", "Your school days: share two facts and one fiction.", []),
    ("this_or_that", "Tea or coffee?", ["Tea", "Coffee"]),
    ("hot_seat", "What is your worst habit?", []),
])
def test_cards_that_follow_their_game_pass(game, text, options):
    from apps.content.validators import game_shape_problem

    assert game_shape_problem(game, text, options) == ""
