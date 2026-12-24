import uuid

import pytest
from rest_framework.test import APIClient

from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.players.models import PlayerProfile


@pytest.mark.django_db
def test_session_setup_eligibility_and_age_capping():
    seed_pilot_database()
    client = APIClient()
    client.get("/api/v1/auth/me/")

    p1 = client.post(
        "/api/v1/players/",
        {"display_name": "Aryan", "age": 24, "adult_verified": True},
        format="json",
    ).json()
    p2 = client.post(
        "/api/v1/players/",
        {"display_name": "Riya", "age": 16},
        format="json",
    ).json()

    # Create draft requesting adult + most_likely_to (min 3) + truth_or_dare
    create_resp = client.post(
        "/api/v1/sessions/",
        {
            "player_ids": [p1["id"], p2["id"]],
            "maturity_mode": "adult",
            "selected_games": ["truth_or_dare", "most_likely_to"],
            "rotation_mode": "sequential",
        },
        format="json",
    )
    assert create_resp.status_code == 201
    session = create_resp.json()
    # Teen player caps maturity mode to 'teen'
    assert session["maturity_mode"] == "teen"

    # Eligibility endpoint explains why most_likely_to is disabled for 2 players
    elig_resp = client.post(f"/api/v1/sessions/{session['id']}/validate-eligibility/")
    assert elig_resp.status_code == 200
    elig_map = {g["slug"]: g for g in elig_resp.json()["games"]}
    assert elig_map["most_likely_to"]["eligible"] is False
    assert "3" in elig_map["most_likely_to"]["reasons"][0]
    assert elig_map["truth_or_dare"]["eligible"] is True


@pytest.mark.django_db
def test_mixed_session_play_concurrency_idempotency_pause_resume_replay_and_history():
    seed_pilot_database()
    client = APIClient()
    client.get("/api/v1/auth/me/")

    p1 = client.post(
        "/api/v1/players/",
        {"display_name": "Sam", "age": 24, "adult_verified": True},
        format="json",
    ).json()
    p2 = client.post(
        "/api/v1/players/",
        {"display_name": "Neha", "age": 23, "adult_verified": True},
        format="json",
    ).json()

    draft = client.post(
        "/api/v1/sessions/",
        {
            "player_ids": [p1["id"], p2["id"]],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["truth_or_dare", "two_truths_and_a_lie"],
            "mood_mode": "surprise",
            "rotation_mode": "sequential",
            "round_limit": 4,
        },
        format="json",
    ).json()

    started = client.post(f"/api/v1/sessions/{draft['id']}/start/").json()
    assert started["status"] == "ACTIVE"
    assert started["current_game_slug"] == "truth_or_dare"
    rev = started["state_revision"]

    # Stale revision -> 409 REVISION_CONFLICT
    stale = client.post(
        f"/api/v1/sessions/{draft['id']}/actions/",
        {
            "action_type": "choose_kind",
            "payload": {"kind": "truth"},
            "expected_revision": rev - 1,
            "idempotency_key": str(uuid.uuid4()),
        },
        format="json",
    )
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "REVISION_CONFLICT"

    # Valid action with idempotency key
    idem_key = str(uuid.uuid4())
    act1 = client.post(
        f"/api/v1/sessions/{draft['id']}/actions/",
        {
            "action_type": "choose_kind",
            "payload": {"kind": "truth"},
            "expected_revision": rev,
            "idempotency_key": idem_key,
        },
        format="json",
    )
    assert act1.status_code == 200
    assert act1.json()["current_round"]["status"] == "PRESENTED"
    assert act1.json()["current_round"]["rendered_payload"]["prompt_text"]

    # Replay exact same idempotency_key -> succeeds cleanly without advancing revision
    replay_idem = client.post(
        f"/api/v1/sessions/{draft['id']}/actions/",
        {
            "action_type": "choose_kind",
            "payload": {"kind": "truth"},
            "expected_revision": rev,
            "idempotency_key": idem_key,
        },
        format="json",
    )
    assert replay_idem.status_code == 200
    assert replay_idem.json()["state_revision"] == act1.json()["state_revision"]

    # Complete round 1 -> advances to round 2 (two_truths_and_a_lie)
    done1 = client.post(
        f"/api/v1/sessions/{draft['id']}/actions/",
        {
            "action_type": "complete",
            "expected_revision": act1.json()["state_revision"],
            "idempotency_key": str(uuid.uuid4()),
        },
        format="json",
    ).json()
    assert done1["current_round_number"] == 2
    assert done1["current_game_slug"] == "two_truths_and_a_lie"

    # Submit secret statements -> lie_index MUST NOT leak in public snapshot
    active_pid = done1["current_round"]["active_player_id"]
    stmt_resp = client.post(
        f"/api/v1/sessions/{draft['id']}/actions/",
        {
            "action_type": "submit_statements",
            "actor_id": active_pid,
            "payload": {
                "statements": ["Truth one", "Truth two", "Clever lie"],
                "lie_index": 2,
            },
            "expected_revision": done1["state_revision"],
            "idempotency_key": str(uuid.uuid4()),
        },
        format="json",
    ).json()
    assert "lie_index" not in stmt_resp["current_round"]["public_state"]

    # Pause & modify player age to 16 -> Resume must enforce safety cap to 'teen'
    paused = client.post(f"/api/v1/sessions/{draft['id']}/pause/").json()
    assert paused["status"] == "PAUSED"
    PlayerProfile.objects.filter(id=p2["source_profile_id"] if "source_profile_id" in p2 else p2["id"]).update(age=16, age_band="teen", adult_verified=False)

    resumed = client.post(f"/api/v1/sessions/{draft['id']}/resume/").json()
    assert resumed["status"] == "ACTIVE"
    assert resumed["maturity_mode"] == "teen"

    # Skip round 2 -> advances cleanly to round 3
    skipped = client.post(f"/api/v1/sessions/{draft['id']}/skip/").json()
    assert skipped["current_round_number"] == 3

    # Finish session -> appears in history without private answers; replay creates a NEW session
    finished = client.post(f"/api/v1/sessions/{draft['id']}/finish/").json()
    assert finished["status"] == "COMPLETED"

    hist = client.get("/api/v1/history/").json()
    assert len(hist) == 1
    assert "lie_index" not in str(hist[0])
    assert "Clever lie" not in str(hist[0])

    replayed = client.post(f"/api/v1/sessions/{draft['id']}/replay/").json()
    assert replayed["id"] != draft["id"]
    assert replayed["status"] == "DRAFT"


@pytest.mark.django_db
def test_multiplayer_room_join_scoped_token_and_report_workflow():
    seed_pilot_database()
    host = APIClient()
    host.get("/api/v1/auth/me/")

    p1 = host.post("/api/v1/players/", {"display_name": "Host", "age": 22}, format="json").json()
    p2 = host.post("/api/v1/players/", {"display_name": "Guest2", "age": 22}, format="json").json()

    draft = host.post(
        "/api/v1/sessions/",
        {
            "player_ids": [p1["id"], p2["id"]],
            "maturity_mode": "teen",
            "locale": "en",
            "selected_games": ["never_have_i_ever"],
            "device_mode": "multi_device",
        },
        format="json",
    ).json()
    started = host.post(f"/api/v1/sessions/{draft['id']}/start/").json()

    room = host.post("/api/v1/rooms/", {"session_id": started["id"]}, format="json")
    assert room.status_code == 201
    code = room.json()["code"]

    guest_client = APIClient()
    join = guest_client.post(
        "/api/v1/rooms/join/",
        {"code": code, "display_name": "Guest2"},
        format="json",
    )
    assert join.status_code == 200
    token = join.json()["participant_token"]

    room_view = guest_client.get(
        f"/api/v1/rooms/{code}/",
        HTTP_X_ROOM_PARTICIPANT_TOKEN=token,
    )
    assert room_view.status_code == 200
    assert room_view.json()["session"]["id"] == started["id"]

    # Report prompt
    report = host.post(
        "/api/v1/reports/",
        {
            "session_id": started["id"],
            "reason": "Awkward phrasing",
            "details": "Test report",
        },
        format="json",
    )
    assert report.status_code == 201
