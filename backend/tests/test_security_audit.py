import uuid
from datetime import timedelta

import pytest
from django.conf import settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.content.models import MaturityBucket, QuestionTemplate, ReviewStatus
from apps.game_sessions.services import create_session_draft, start_session
from apps.groups.models import SavedGroup
from apps.intelligence.gateway import GeminiGateway, GeminiUnavailableError
from apps.intelligence.models import AIBudgetLedger
from apps.multiplayer.models import Room, RoomParticipant
from apps.players.models import PlayerProfile


@pytest.mark.django_db
def test_display_mode_requires_display_token_or_host():
    seed_pilot_database()
    host = UserAccount.objects.create_user(display_name="Host")
    p1 = PlayerProfile.objects.create(owner=host, display_name="P1", age=22)
    p2 = PlayerProfile.objects.create(owner=host, display_name="P2", age=22)
    sess = create_session_draft(
        host,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "normal",
            "locale": "en",
            "selected_games": ["never_have_i_ever"],
        },
    )
    start_session(sess)

    host_client = APIClient()
    host_client.force_authenticate(user=host)
    created = host_client.post(
        "/api/v1/rooms/", {"session_id": str(sess.id)}, format="json"
    )
    assert created.status_code == 201
    code = created.json()["code"]
    display_token = created.json()["display_token"]

    anon = APIClient()
    # Unauthenticated display=1 must fail with 403
    denied = anon.get(f"/api/v1/rooms/{code}/?display=1")
    assert denied.status_code == 403

    # Wrong display token must fail with 403
    wrong = anon.get(
        f"/api/v1/rooms/{code}/?display=1",
        HTTP_X_ROOM_DISPLAY_TOKEN="wrong-token",
    )
    assert wrong.status_code == 403

    # Valid display token succeeds and does not leak secrets
    allowed = anon.get(
        f"/api/v1/rooms/{code}/?display=1",
        HTTP_X_ROOM_DISPLAY_TOKEN=display_token,
    )
    assert allowed.status_code == 200
    body = allowed.json()
    assert "display_token" not in body
    assert "participant_token" not in str(body)

    # Host can access display=1 directly without display_token header
    host_disp = host_client.get(f"/api/v1/rooms/{code}/?display=1")
    assert host_disp.status_code == 200


@pytest.mark.django_db
def test_expired_room_is_rejected_everywhere():
    seed_pilot_database()
    host = UserAccount.objects.create_user(display_name="HostExp")
    p1 = PlayerProfile.objects.create(owner=host, display_name="P1", age=22)
    p2 = PlayerProfile.objects.create(owner=host, display_name="P2", age=22)
    sess = create_session_draft(
        host,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "normal",
            "locale": "en",
            "selected_games": ["never_have_i_ever"],
        },
    )
    start_session(sess)
    room = Room.objects.create(
        session=sess,
        expires_at=timezone.now() - timedelta(minutes=5),
    )
    part = RoomParticipant.objects.create(room=room, display_name="Guest", is_ready=True)

    anon = APIClient()
    assert anon.get(f"/api/v1/rooms/{room.code}/", HTTP_X_ROOM_PARTICIPANT_TOKEN=part.participant_token).status_code == 404
    assert anon.post(f"/api/v1/rooms/{room.code}/ready/", {"is_ready": True}, format="json", HTTP_X_ROOM_PARTICIPANT_TOKEN=part.participant_token).status_code == 404
    assert anon.post(f"/api/v1/rooms/{room.code}/action/", {"action_type": "next_round"}, format="json", HTTP_X_ROOM_PARTICIPANT_TOKEN=part.participant_token).status_code == 404


@pytest.mark.django_db
def test_cross_account_isolation_players_groups_and_sessions():
    seed_pilot_database()
    user_a = UserAccount.objects.create_user(display_name="UserA")
    user_b = UserAccount.objects.create_user(display_name="UserB")
    p1 = PlayerProfile.objects.create(owner=user_a, display_name="A1", age=24)
    p2 = PlayerProfile.objects.create(owner=user_a, display_name="A2", age=24)
    grp = SavedGroup.objects.create(owner=user_a, name="SecretGroup")
    sess = create_session_draft(
        user_a,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "normal",
            "locale": "en",
            "selected_games": ["truth_or_dare"],
        },
    )

    client_b = APIClient()
    client_b.force_authenticate(user=user_b)
    assert client_b.get(f"/api/v1/players/{p1.id}/").status_code == 404
    assert client_b.get(f"/api/v1/groups/{grp.id}/").status_code == 404
    assert client_b.get(f"/api/v1/sessions/{sess.id}/").status_code == 404
    assert client_b.post(f"/api/v1/sessions/{sess.id}/start/").status_code == 404


@pytest.mark.django_db
def test_session_partial_update_revision_conflict_and_invalid_game_rejected():
    seed_pilot_database()
    owner = UserAccount.objects.create_user(display_name="RevHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="R1", age=22)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="R2", age=22)
    sess = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "normal",
            "locale": "en",
            "selected_games": ["truth_or_dare"],
        },
    )

    client = APIClient()
    client.force_authenticate(user=owner)
    conflict = client.patch(
        f"/api/v1/sessions/{sess.id}/",
        {"expected_revision": 999, "locale": "hinglish"},
        format="json",
    )
    assert conflict.status_code == 409

    bad_locale = client.patch(
        f"/api/v1/sessions/{sess.id}/",
        {"expected_revision": sess.state_revision, "locale": "hi"},
        format="json",
    )
    assert bad_locale.status_code == 200
    assert bad_locale.json()["locale"] == "en"

    sess.refresh_from_db()
    bad_game = client.patch(
        f"/api/v1/sessions/{sess.id}/",
        {"expected_revision": sess.state_revision, "selected_games": ["nonexistent_game"]},
        format="json",
    )
    assert bad_game.status_code == 400


@pytest.mark.django_db
def test_offline_sync_rejects_adult_synthetic_and_invalid_slugs():
    seed_pilot_database()
    owner = UserAccount.objects.create_user(display_name="SyncSec")
    api = APIClient()
    api.force_authenticate(user=owner)

    adult_tpl = QuestionTemplate.objects.filter(
        review_status=ReviewStatus.APPROVED, maturity_bucket=MaturityBucket.ADULT
    ).first()
    assert adult_tpl is not None

    bad_adult = api.post(
        "/api/v1/sessions/sync-offline/",
        {
            "client_session_id": str(uuid.uuid4()),
            "maturity_mode": "adult",
            "selected_games": ["truth_or_dare"],
            "players": [{"display_name": "A"}, {"display_name": "B"}],
            "rounds": [{"game_slug": "truth_or_dare", "template_id": str(adult_tpl.id)}],
        },
        format="json",
    )
    assert bad_adult.status_code == 400

    bad_game = api.post(
        "/api/v1/sessions/sync-offline/",
        {
            "client_session_id": str(uuid.uuid4()),
            "maturity_mode": "normal",
            "selected_games": ["bogus_slug"],
            "players": [{"display_name": "A"}, {"display_name": "B"}],
            "rounds": [],
        },
        format="json",
    )
    assert bad_game.status_code == 400


@pytest.mark.django_db
def test_gemini_atomic_budget_ledger_enforces_daily_limits_and_releases_on_failure():
    gw = GeminiGateway(
        api_key="",
        daily_budget=1000,
        daily_usd_limit=0.05,
    )
    gw._reserve_budget(est_tokens=600, est_usd=0.03)
    with pytest.raises(GeminiUnavailableError):
        gw._reserve_budget(est_tokens=500, est_usd=0.01)
    with pytest.raises(GeminiUnavailableError):
        gw._reserve_budget(est_tokens=100, est_usd=0.03)

    ledger = AIBudgetLedger.objects.get(budget_date=timezone.now().date())
    assert ledger.reserved_tokens == 600
    assert ledger.reserved_usd == pytest.approx(0.03)

    # Committing 0 actual usage (failure rollback) releases reservation
    gw._commit_budget(est_tokens=600, est_usd=0.03, actual_tokens=0, actual_usd=0.0)
    ledger.refresh_from_db()
    assert ledger.reserved_tokens == 0
    assert ledger.reserved_usd == pytest.approx(0.0)


def test_rate_limiting_throttles_configured():
    rates = settings.REST_FRAMEWORK.get("DEFAULT_THROTTLE_RATES", {})
    assert "anon" in rates and "user" in rates
    assert len(settings.REST_FRAMEWORK.get("DEFAULT_THROTTLE_CLASSES", [])) >= 2
