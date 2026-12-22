from apps.content.validators import (
    compute_semantic_fingerprint,
    is_near_duplicate,
    screen_template_content,
)
from apps.games.engines.core_games import FiveSecondRuleEngine, RapidFireEngine


def test_rapid_fire_and_five_second_engines_respect_timer_hint_seconds():
    rf = RapidFireEngine()
    rs_custom = rf.create_round(
        {"configuration": {"rapid_fire_seconds": 30}},
        active_player_id="p1",
        target_player_id="p2",
        prompt_payload={"timer_hint_seconds": 15, "coordination_mode": "table_coordinated"},
    )
    assert rs_custom.public_state["timer_seconds"] == 15
    assert rs_custom.public_state["coordination_mode"] == "table_coordinated"

    rs_default = rf.create_round(
        {"configuration": {"rapid_fire_seconds": 25}},
        active_player_id="p1",
        target_player_id=None,
        prompt_payload={},
    )
    assert rs_default.public_state["timer_seconds"] == 25
    assert rs_default.public_state["coordination_mode"] == "engine_tracked"

    fs = FiveSecondRuleEngine()
    fs_custom = fs.create_round(
        {"configuration": {"five_second_seconds": 5}},
        active_player_id="p1",
        target_player_id=None,
        prompt_payload={"timer_hint_seconds": 10},
    )
    assert fs_custom.public_state["timer_seconds"] == 10


def test_selected_subgroup_placeholder_requires_subgroup_targeting():
    bad = screen_template_content(
        "When {selected_subgroup} whisper together, the room freezes.",
        maturity_bucket="teen",
        game_id="hot_seat",
        prompt_kind="hot_seat",
        targeting_type="ALL_PLAYERS",
    )
    assert bad.passed is False
    assert any("SUBGROUP" in r for r in bad.reasons)

    good = screen_template_content(
        "When {selected_subgroup} whisper together, the room freezes.",
        maturity_bucket="teen",
        game_id="hot_seat",
        prompt_kind="hot_seat",
        targeting_type="SUBGROUP",
    )
    assert good.passed is True


def test_improved_conceptual_dedup_catches_paraphrases_without_false_positives():
    a = "Never have I ever opened the fridge three times hoping new snacks appeared."
    b = "Never have I ever opening the fridge four times hoping new snacks appeared."
    assert is_near_duplicate(compute_semantic_fingerprint(a), compute_semantic_fingerprint(b), a, b) is True

    # Genuinely distinct questions sharing boilerplate & topic word "party" must NOT collide
    c = "Wrong answers only: Why do guests linger 40 minutes at the door saying goodbye?"
    d = "Wrong answers only: Why does the ceiling fan click ONLY when guests stay overnight?"
    assert is_near_duplicate(compute_semantic_fingerprint(c), compute_semantic_fingerprint(d), c, d) is False


def test_cvc_scoring_boilerplate_does_not_cause_false_duplicate_collisions():
    cvc_a = (
        "{couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}: "
        "5s each, name 3 fridge-opening excuses. Trio=1pt; tie: bonus word!"
    )
    cvc_b = (
        "{couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}: "
        "5s each, name 3 monsoon snacks. Trio=1pt; tie: bonus snack!"
    )
    cvc_b_dup = (
        "{couple_1_player_1} & {couple_1_player_2} vs {couple_2_player_1} & {couple_2_player_2}: "
        "5s each, name 3 rainy monsoon snacks. Trio=1pt; tie: bonus snack!"
    )
    assert is_near_duplicate(compute_semantic_fingerprint(cvc_a), compute_semantic_fingerprint(cvc_b), cvc_a, cvc_b) is False
    assert is_near_duplicate(compute_semantic_fingerprint(cvc_b), compute_semantic_fingerprint(cvc_b_dup), cvc_b, cvc_b_dup) is True
