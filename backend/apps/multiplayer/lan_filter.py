"""Privacy filtering and safety helpers for local Wi-Fi / hotspot multiplayer.

The host phone is authoritative and never sends private answers, unrevealed votes,
or database secrets to other phones before the reveal step.
"""

from __future__ import annotations

import copy


def sanitize_snapshot_for_viewer(
    snapshot: dict,
    viewer_player_id: str | None = None,
    *,
    is_host: bool = False,
) -> dict:
    """Return a deep copy of a GameSession snapshot safe to transmit to one player's phone."""
    safe = copy.deepcopy(snapshot)
    rnd = safe.get("current_round")
    if not isinstance(rnd, dict):
        return safe

    # Always strip private_state if a serializer ever included it.
    rnd.pop("private_state", None)
    public = rnd.get("public_state")
    if not isinstance(public, dict):
        return safe

    status = str(rnd.get("status") or "")
    game = str(rnd.get("game_slug") or "")
    active_id = rnd.get("active_player_id")
    is_active = bool(viewer_player_id and active_id and str(viewer_player_id) == str(active_id))

    if status != "REVEAL":
        if game == "two_truths_and_a_lie":
            if not is_active and not is_host:
                public.pop("lie_index", None)
            elif not is_active:
                # Even on the host screen in multi-phone mode, hide the lie before reveal so nobody peeks!
                public.pop("lie_index", None)
        elif game == "friendship_test":
            public.pop("secret_answer", None)
            public.pop("guesses", None)
            public.pop("matched_player_ids", None)
        elif game == "wrong_answers_only":
            public.pop("submissions", None)
        elif game == "never_have_i_ever":
            public.pop("responses", None)
            public.pop("have_count", None)
            public.pop("never_count", None)
            public.pop("pass_count", None)
        elif game == "most_likely_to":
            public.pop("votes", None)
            public.pop("tally", None)
            public.pop("winner_ids", None)
        elif game == "would_you_rather":
            public.pop("choices", None)
            public.pop("pct_a", None)
            public.pop("pct_b", None)

    return safe


def compute_room_max_maturity(players: list[dict]) -> str:
    """Compute the highest safe maturity mode allowed for a set of connected players.

    A joining player who is a child, teen, unknown age, or unverified adult always
    caps the entire room — nobody can silently enter an adult session.
    """
    if not players:
        return "normal"
    has_child_or_unknown = False
    has_teen = False
    all_verified_adults = True

    for p in players:
        age = p.get("age")
        band = str(p.get("age_band") or "").lower()
        verified = bool(p.get("adult_verified"))
        if not band and isinstance(age, int):
            if age < 13:
                band = "child"
            elif age < 18:
                band = "teen"
            else:
                band = "adult"
        if band in {"child", "unknown", ""}:
            has_child_or_unknown = True
            all_verified_adults = False
        elif band == "teen":
            has_teen = True
            all_verified_adults = False
        elif band == "adult":
            if not verified:
                all_verified_adults = False
        else:
            has_child_or_unknown = True
            all_verified_adults = False

    if has_child_or_unknown:
        return "normal"
    if has_teen or not all_verified_adults:
        return "teen"
    return "adult"


def authorize_lan_action(
    *,
    action_type: str,
    sender_player_id: str | None,
    is_host: bool,
    round_state: dict | None,
) -> tuple[bool, str | None]:
    """Validate whether a player phone may perform an action in local multiplayer."""
    host_only = {"skip", "decline", "pause", "resume", "finish", "complete", "reveal", "pick_winner", "judge", "finish_burst"}
    if action_type in host_only and not is_host:
        return False, "Only the host can do that."

    if not round_state:
        return (True, None) if is_host else (False, "No active round.")

    active_id = round_state.get("active_player_id")
    secret_actions = {"submit_statements", "submit_secret_answer", "choose_kind", "pick_option"}
    if action_type in secret_actions and active_id:
        if not sender_player_id or str(sender_player_id) != str(active_id):
            return False, "Wait for your turn to do that."

    return True, None
