"""Unit tests for local Wi-Fi / hotspot multiplayer privacy, safety, and authorization."""

from apps.multiplayer.lan_filter import (
    authorize_lan_action,
    compute_room_max_maturity,
    sanitize_snapshot_for_viewer,
)


def _snapshot(game_slug: str, status: str, public_state: dict, active_id: str = "p1") -> dict:
    return {
        "id": "s1",
        "status": "ACTIVE",
        "state_revision": 3,
        "current_round": {
            "id": "r1",
            "game_slug": game_slug,
            "status": status,
            "active_player_id": active_id,
            "public_state": public_state,
            "private_state": {"secret": "must_never_leak"},
        },
    }


def test_friendship_test_hides_secret_answer_until_reveal():
    snap = _snapshot(
        "friendship_test",
        "COLLECTING",
        {"secret_answer": "Pizza", "guesses": {"p2": "Pasta"}, "guess_count": 1},
    )
    for viewer, is_host in [("p1", True), ("p2", False), ("p3", False)]:
        safe = sanitize_snapshot_for_viewer(snap, viewer, is_host=is_host)
        rnd = safe["current_round"]
        assert "private_state" not in rnd
        assert "secret_answer" not in rnd["public_state"]
        assert "guesses" not in rnd["public_state"]
        assert rnd["public_state"]["guess_count"] == 1

    reveal = _snapshot(
        "friendship_test",
        "REVEAL",
        {"secret_answer": "Pizza", "matched_player_ids": ["p2"]},
    )
    safe_reveal = sanitize_snapshot_for_viewer(reveal, "p2", is_host=False)
    assert safe_reveal["current_round"]["public_state"]["secret_answer"] == "Pizza"


def test_two_truths_hides_lie_index_before_reveal():
    snap = _snapshot("two_truths_and_a_lie", "COLLECTING", {"statements": ["a", "b", "c"], "lie_index": 2, "guess_count": 1})
    safe_guest = sanitize_snapshot_for_viewer(snap, "p2", is_host=False)
    assert "lie_index" not in safe_guest["current_round"]["public_state"]
    assert safe_guest["current_round"]["public_state"]["guess_count"] == 1


def test_voting_games_hide_votes_and_tallies_before_reveal():
    for game, hidden_keys in [
        ("most_likely_to", ["votes", "tally", "winner_ids"]),
        ("never_have_i_ever", ["responses", "have_count", "never_count", "pass_count"]),
        ("would_you_rather", ["choices", "pct_a", "pct_b"]),
        ("wrong_answers_only", ["submissions"]),
    ]:
        pub = {k: "secret" for k in hidden_keys}
        pub["vote_count"] = 2
        snap = _snapshot(game, "COLLECTING", pub)
        safe = sanitize_snapshot_for_viewer(snap, "p2", is_host=False)
        for k in hidden_keys:
            assert k not in safe["current_round"]["public_state"], f"{game} leaked {k}"
        assert safe["current_round"]["public_state"]["vote_count"] == 2


def test_room_max_maturity_never_promotes_younger_or_unverified_joiner():
    assert compute_room_max_maturity([{"age": 22, "adult_verified": True}, {"age": 24, "adult_verified": True}]) == "adult"
    assert compute_room_max_maturity([{"age": 22, "adult_verified": True}, {"age": 24, "adult_verified": False}]) == "teen"
    assert compute_room_max_maturity([{"age": 22, "adult_verified": True}, {"age": 16, "adult_verified": False}]) == "teen"
    assert compute_room_max_maturity([{"age": 22, "adult_verified": True}, {"age": 11, "adult_verified": False}]) == "normal"
    assert compute_room_max_maturity([{"age": 22, "adult_verified": True}, {"age": None, "adult_verified": False}]) == "normal"


def test_authorize_lan_action_enforces_host_and_turn_ownership():
    rnd = {"active_player_id": "p1"}
    ok, _ = authorize_lan_action(action_type="skip", sender_player_id="p2", is_host=False, round_state=rnd)
    assert not ok
    ok, _ = authorize_lan_action(action_type="skip", sender_player_id="p1", is_host=True, round_state=rnd)
    assert ok
    ok, _ = authorize_lan_action(action_type="reveal", sender_player_id="p2", is_host=False, round_state=rnd)
    assert not ok
    ok, _ = authorize_lan_action(action_type="choose_kind", sender_player_id="p2", is_host=False, round_state=rnd)
    assert not ok
    ok, _ = authorize_lan_action(action_type="choose_kind", sender_player_id="p1", is_host=False, round_state=rnd)
    assert ok
    ok, _ = authorize_lan_action(action_type="submit_vote", sender_player_id="p2", is_host=False, round_state=rnd)
    assert ok
