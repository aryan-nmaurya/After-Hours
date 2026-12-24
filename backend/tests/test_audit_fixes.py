"""Regressions for the defects listed in docs/UI_AUDIT.md section 0."""

import pytest
from rest_framework.test import APIClient

from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.games.engines.base import RoundActionInput, RoundState
from apps.games.engines.core_games import (
    FinishTheSentenceEngine,
    FriendshipTestEngine,
    TwoTruthsAndALieEngine,
    WrongAnswersOnlyEngine,
)


@pytest.mark.parametrize(
    "engine,status,action,payload,read",
    [
        (WrongAnswersOnlyEngine(), "PRESENTED", "submit_answer", {"text": "it's <me>"},
         lambda s: s.private_state["submissions"]["a"]),
        (FinishTheSentenceEngine(), "PRESENTED", "complete", {"text": "it's <me>"},
         lambda s: s.public_state["completion_preview"]),
        (TwoTruthsAndALieEngine(), "SELECTING", "submit_statements",
         {"statements": ["it's <me>", "b", "c"], "lie_index": 0},
         lambda s: s.public_state["statements"][0]),
        (FriendshipTestEngine(), "SELECTING", "submit_secret_answer", {"answer": "it's <me>"},
         lambda s: s.private_state["secret_answer"]),
    ],
)
def test_player_text_is_stored_as_typed(engine, status, action, payload, read):
    state = RoundState(game_slug=engine.slug, status=status, private_state={})
    result = engine.apply_action(state, RoundActionInput(action, "a", payload))
    assert read(result.round_state) == "it's <me>"


@pytest.mark.parametrize("header", ["x-room-participant-token", "x-room-display-token"])
def test_cross_origin_room_headers_are_allowed(header):
    response = APIClient().options(
        "/api/v1/rooms/ABCD/actions/",
        HTTP_ORIGIN="http://localhost:3000",
        HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        HTTP_ACCESS_CONTROL_REQUEST_HEADERS=header,
    )
    assert header in response.headers.get("access-control-allow-headers", "")


def _room(game: str):
    seed_pilot_database()
    host = APIClient()
    host.get("/api/v1/auth/me/")
    ids = [
        host.post("/api/v1/players/", {"display_name": n, "age": 24, "adult_verified": True},
                  format="json").json()["id"]
        for n in ("Sam", "Riya", "Kai")
    ]
    session = host.post("/api/v1/sessions/", {"player_ids": ids, "selected_games": [game]},
                        format="json").json()
    session = host.post(f"/api/v1/sessions/{session['id']}/start/").json()
    room = host.post("/api/v1/rooms/", {"session_id": session["id"]}, format="json").json()
    return session, room


def _join(room, name):
    guest = APIClient()
    joined = guest.post("/api/v1/rooms/join/", {"code": room["code"], "display_name": name},
                        format="json").json()
    return guest, {"HTTP_X_ROOM_PARTICIPANT_TOKEN": joined["participant_token"]}


@pytest.mark.django_db
def test_only_the_active_player_can_lock_the_secret():
    session, room = _room("two_truths_and_a_lie")
    active = session["current_round"]["active_player_id"]
    names = {p["id"]: p["display_name"] for p in session["players"]}
    url = f"/api/v1/rooms/{room['code']}/actions/"
    body = {"action_type": "submit_statements",
            "payload": {"statements": ["a", "b", "c"], "lie_index": 1}}

    other, token = _join(room, next(n for i, n in names.items() if i != active))
    assert other.post(url, body, format="json", **token).status_code == 403

    teller, token = _join(room, names[active])
    assert teller.post(url, body, format="json", **token).status_code == 200


@pytest.mark.django_db
def test_joiner_whose_name_matches_no_player_can_still_vote():
    session, room = _room("would_you_rather")
    guest, token = _join(room, "Stranger")
    response = guest.post(
        f"/api/v1/rooms/{room['code']}/actions/",
        {"action_type": "cast_choice", "payload": {"option": "A"}},
        format="json",
        **token,
    )
    assert response.status_code == 200
    assert response.json()["current_round"]["public_state"]["vote_count"] == 1


@pytest.mark.django_db
@pytest.mark.parametrize("new_age,band", [(None, "unknown"), (15, "teen")])
def test_editing_an_age_away_from_adult_removes_the_adult_confirmation(new_age, band):
    client = APIClient()
    client.get("/api/v1/auth/me/")
    player = client.post("/api/v1/players/", {"display_name": "Sam", "age": 30, "adult_verified": True},
                         format="json").json()
    assert player["adult_verified"]
    edited = client.patch(f"/api/v1/players/{player['id']}/", {"age": new_age}, format="json").json()
    assert (edited["age_band"], edited["adult_verified"]) == (band, False)
