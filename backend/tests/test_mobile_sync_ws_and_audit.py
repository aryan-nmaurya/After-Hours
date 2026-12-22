import uuid

import pytest
from channels.testing import WebsocketCommunicator
from rest_framework.test import APIClient

from afterhours.asgi import application
from apps.accounts.models import UserAccount
from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.content.models import MaturityBucket, QuestionLocalization, QuestionTemplate, ReviewStatus
from apps.content.validators import compute_canonical_hash
from apps.game_sessions.services import create_session_draft
from apps.intelligence.gateway import GeminiGateway, GeminiUnavailableError
from apps.intelligence.models import AIUsageLog
from apps.players.models import PlayerProfile


@pytest.mark.django_db
def test_mobile_jwt_issue_refresh_rotation_and_revoke():
    client = APIClient()

    # Mobile guest token provisioning (no cookies required)
    tok_resp = client.post(
        "/api/v1/auth/token/",
        {"guest": True, "display_name": "Flutter Guest"},
        format="json",
    )
    assert tok_resp.status_code == 200
    tokens = tok_resp.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens

    # Authenticate API call purely with Bearer JWT
    api = APIClient()
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access_token']}")
    p_resp = api.post("/api/v1/players/", {"display_name": "MobilePlayer", "age": 23}, format="json")
    assert p_resp.status_code == 201

    # Refresh rotates token and invalidates prior refresh token
    ref_resp = client.post(
        "/api/v1/auth/token/refresh/",
        {"refresh_token": tokens["refresh_token"]},
        format="json",
    )
    assert ref_resp.status_code == 200
    new_tokens = ref_resp.json()
    assert new_tokens["refresh_token"] != tokens["refresh_token"]

    # Replaying old refresh token fails with 401
    replay_resp = client.post(
        "/api/v1/auth/token/refresh/",
        {"refresh_token": tokens["refresh_token"]},
        format="json",
    )
    assert replay_resp.status_code == 401

    # Revoke new refresh token
    rev_resp = client.post(
        "/api/v1/auth/token/revoke/",
        {"refresh_token": new_tokens["refresh_token"]},
        format="json",
    )
    assert rev_resp.status_code == 200
    assert (
        client.post(
            "/api/v1/auth/token/refresh/",
            {"refresh_token": new_tokens["refresh_token"]},
            format="json",
        ).status_code
        == 401
    )


@pytest.mark.django_db
def test_offline_gameplay_sync_is_idempotent():
    seed_pilot_database()
    client = APIClient()
    tok = client.post("/api/v1/auth/token/", {"guest": True}, format="json").json()
    api = APIClient()
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {tok['access_token']}")

    tpl = QuestionTemplate.objects.filter(
        review_status=ReviewStatus.APPROVED,
        maturity_bucket__in=["normal", "teen"],
    ).first()
    client_sess_id = str(uuid.uuid4())
    payload = {
        "client_session_id": client_sess_id,
        "maturity_mode": "normal",
        "locale": "en",
        "selected_games": ["truth_or_dare"],
        "players": [
            {"display_name": "Aarav", "score": 3},
            {"display_name": "Mira", "score": 2},
        ],
        "rounds": [
            {
                "round_number": 1,
                "game_slug": "truth_or_dare",
                "status": "COMPLETED",
                "template_id": str(tpl.id),
            }
        ],
    }

    r1 = api.post("/api/v1/sessions/sync-offline/", payload, format="json")
    assert r1.status_code == 201
    sess_id = r1.json()["id"]

    # Idempotent retry returns same session without duplicating
    r2 = api.post("/api/v1/sessions/sync-offline/", payload, format="json")
    assert r2.status_code == 200
    assert r2.json()["id"] == sess_id


@pytest.mark.django_db
def test_multiplayer_participant_room_action_and_synthetic_isolation():
    seed_pilot_database()
    host = APIClient()
    host.get("/api/v1/auth/me/")
    p1 = host.post("/api/v1/players/", {"display_name": "Host", "age": 24}, format="json").json()
    p2 = host.post("/api/v1/players/", {"display_name": "GuestTwo", "age": 24}, format="json").json()

    # Synthetic benchmark template must NEVER leak into live gameplay or coverage matrix
    syn = QuestionTemplate.objects.create(
        canonical_key="syn_isolated_1",
        game_id="never_have_i_ever",
        prompt_kind="statement",
        maturity_bucket=MaturityBucket.NORMAL,
        minimum_age=0,
        review_status=ReviewStatus.APPROVED,
        is_synthetic=True,
        canonical_hash=compute_canonical_hash("never_have_i_ever", "Synthetic only test item"),
        semantic_cluster_id="syn_c",
    )
    QuestionLocalization.objects.create(
        template=syn, locale="en", prompt_text="Synthetic only test item", review_status=ReviewStatus.APPROVED
    )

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
    assert started["current_round"]["rendered_payload"]["template_id"] != str(syn.id)

    room = host.post("/api/v1/rooms/", {"session_id": started["id"]}, format="json").json()
    join = APIClient().post(
        "/api/v1/rooms/join/",
        {"code": room["code"], "display_name": "GuestTwo"},
        format="json",
    ).json()

    # Joined participant submits vote via room action endpoint
    act_resp = APIClient().post(
        f"/api/v1/rooms/{room['code']}/actions/",
        {
            "action_type": "submit_response",
            "payload": {"choice": "have"},
            "expected_revision": started["state_revision"],
            "idempotency_key": str(uuid.uuid4()),
        },
        format="json",
        HTTP_X_ROOM_PARTICIPANT_TOKEN=join["participant_token"],
    )
    assert act_resp.status_code == 200
    assert act_resp.json()["current_round"]["public_state"]["response_count"] == 1


@pytest.mark.asyncio
@pytest.mark.django_db(transaction=True)
async def test_websocket_room_auth_and_snapshot():
    from asgiref.sync import sync_to_async

    def setup_room():
        seed_pilot_database()
        owner = UserAccount.objects.create_user(display_name="WsHost")
        p1 = PlayerProfile.objects.create(owner=owner, display_name="P1", age=22)
        p2 = PlayerProfile.objects.create(owner=owner, display_name="P2", age=22)
        sess = create_session_draft(
            owner,
            {
                "player_ids": [str(p1.id), str(p2.id)],
                "maturity_mode": "normal",
                "locale": "en",
                "selected_games": ["never_have_i_ever"],
            },
        )
        from apps.game_sessions.services import start_session
        from apps.multiplayer.models import Room, RoomParticipant

        start_session(sess)
        room = Room.objects.create(session=sess)
        part = RoomParticipant.objects.create(room=room, display_name="P2", is_ready=True)
        return room.code, part.participant_token, room.display_token

    code, token, display_token = await sync_to_async(setup_room)()

    # 1. URL query-string ?token= must be rejected immediately (code 4400)
    qs_comm = WebsocketCommunicator(application, f"/ws/rooms/{code}/?token={token}")
    connected, close_code = await qs_comm.connect()
    assert connected is False
    assert close_code == 4400

    # 2. Unauthenticated connection that tries an action without authenticating is rejected
    unauth_comm = WebsocketCommunicator(application, f"/ws/rooms/{code}/")
    connected, _ = await unauth_comm.connect()
    assert connected is True
    await unauth_comm.send_json_to({"type": "ping"})
    resp = await unauth_comm.receive_output()
    assert resp["type"] == "websocket.close"
    assert resp["code"] == 4403

    # 3. Post-connect authenticate frame with participant token succeeds
    good_comm = WebsocketCommunicator(application, f"/ws/rooms/{code}/")
    connected, _ = await good_comm.connect()
    assert connected is True
    await good_comm.send_json_to({"type": "authenticate", "token": token})
    msg = await good_comm.receive_json_from()
    assert msg["type"] == "snapshot"
    assert "private_state" not in str(msg)
    await good_comm.disconnect()

    # 4. Post-connect authenticate frame with display_token succeeds
    disp_comm = WebsocketCommunicator(application, f"/ws/rooms/{code}/")
    connected, _ = await disp_comm.connect()
    assert connected is True
    await disp_comm.send_json_to({"type": "authenticate", "display_token": display_token})
    dmsg = await disp_comm.receive_json_from()
    assert dmsg["type"] == "snapshot"
    await disp_comm.disconnect()


@pytest.mark.django_db
def test_gemini_cost_estimator_usd_limit_and_cluster_resolve():
    reviewer = UserAccount.objects.create_user(
        username="rev2@afterhours.test",
        email="rev2@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    client = APIClient()
    client.force_authenticate(user=reviewer)

    est = client.get("/api/v1/admin/generation-estimate/")
    assert est.status_code == 200
    assert est.json()["combined_templates"] == 15000
    assert est.json()["combined_localizations"] == 15000
    assert est.json()["estimated_usd"] > 0

    # USD budget limit check
    AIUsageLog.objects.create(
        model_name="gemini-2.5-flash",
        prompt_tokens=1_000_000,
        completion_tokens=1_000_000,
        total_tokens=2_000_000,
        estimated_cost_usd=5.0,
        success=True,
    )
    gw = GeminiGateway(api_key="fake", daily_budget=10_000_000, daily_usd_limit=1.0)
    with pytest.raises(GeminiUnavailableError, match="USD"):
        gw.generate_batch(
            game_id="truth_or_dare",
            prompt_kind="truth",
            maturity_bucket="normal",
            batch_size=5,
        )

    # Duplicate semantic cluster merge/retire
    t1 = QuestionTemplate.objects.create(
        canonical_key="dup_1",
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket=MaturityBucket.NORMAL,
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("truth_or_dare", "Dup one"),
        semantic_cluster_id="cluster_dup_x",
    )
    t2 = QuestionTemplate.objects.create(
        canonical_key="dup_2",
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket=MaturityBucket.NORMAL,
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("truth_or_dare", "Dup two"),
        semantic_cluster_id="cluster_dup_x",
    )
    res = client.post(
        "/api/v1/admin/clusters/resolve/",
        {"cluster_id": "cluster_dup_x", "keep_template_id": str(t1.id)},
        format="json",
    )
    assert res.status_code == 200
    t2.refresh_from_db()
    assert t2.review_status == ReviewStatus.RETIRED
