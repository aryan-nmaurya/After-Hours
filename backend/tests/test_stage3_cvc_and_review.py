import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.content.models import (
    ContentReview,
    LifecycleState,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.retrieval import parse_couple_vs_couple_meta
from apps.intelligence.blind_eval import serialize_template_for_blind_eval

User = get_user_model()


def test_blind_eval_serializer_includes_options_and_mechanics_without_leaking_key():
    tmpl = QuestionTemplate(
        canonical_key="ag_s3c1_013",
        game_id="this_or_that",
        prompt_kind="binary",
        maturity_bucket="teen",
        primary_mood="funny",
        intensity=2,
        targeting_type="COUPLE_VS_COUPLE",
        timer_hint_seconds=15,
        physical_contact_type="none",
        requires_mutual_willingness=False,
        option_schema={
            "coordination_mode": "table_coordinated",
            "cvc_meta": {"scoring_rule": "Match = 1 pt", "tie_breaker": "Crowd vote"},
        },
    )
    payload = serialize_template_for_blind_eval(
        tmpl,
        en_text="Pick your hill to die on:",
        en_options=["Maggi soupy", "Maggi dry"],
    )
    assert "canonical_key" not in payload
    assert "provenance" not in payload
    assert payload["options"]["en"] == ["Maggi soupy", "Maggi dry"]
    assert set(payload["options"]) == {"en"}
    assert payload["timer_hint_seconds"] == 15
    assert payload["coord"] == "table_coordinated"
    assert payload["cvc_meta"]["scoring_rule"] == "Match = 1 pt"
    assert payload["prompt_kind"] == "binary"


def test_parse_couple_vs_couple_meta_legacy_and_structured():
    legacy = (
        "Aryan & Ananya vs Rohan & Priya: 15s sync-pick dream anniversary city. "
        "Match=1pt; tie: 5s souvenir!"
    )
    meta = parse_couple_vs_couple_meta(legacy, targeting_type="COUPLE_VS_COUPLE")
    assert meta is not None
    assert meta["couple_a_label"] == "Aryan & Ananya"
    assert meta["couple_b_label"] == "Rohan & Priya"
    assert meta["matchup_label"] == "Aryan & Ananya vs Rohan & Priya"
    assert "dream anniversary city" in meta["instructions"]
    assert "1" in meta["scoring_rule"]
    assert "souvenir" in meta["tie_breaker"].lower()

    structured = parse_couple_vs_couple_meta(
        "Pick the first trip souvenir both partners remember.",
        targeting_type="COUPLE_VS_COUPLE",
        stored_meta={"scoring_rule": "Exact match = 1 pt", "tie_breaker": "Crowd applause"},
        vars_map={
            "couple_1_player_1": "Maya",
            "couple_1_player_2": "Kabir",
            "couple_2_player_1": "Neha",
            "couple_2_player_2": "Dev",
        },
    )
    assert structured["matchup_label"] == "Maya & Kabir vs Neha & Dev"
    assert structured["instructions"] == "Pick the first trip souvenir both partners remember."
    assert structured["scoring_rule"] == "Exact match = 1 pt"
    assert structured["tie_breaker"] == "Crowd applause"

    assert parse_couple_vs_couple_meta("Normal prompt", targeting_type="ALL_PLAYERS") is None


@pytest.mark.django_db
def test_restricted_review_mode_filters_rewrite_batch_history_and_playtest_auth():
    reviewer = User.objects.create_user(
        email="rev@afterhours.test",
        username="rev_s3",
        password="pw",
        is_reviewer=True,
    )
    regular = User.objects.create_user(
        email="player@afterhours.test",
        username="player_s3",
        password="pw",
        is_reviewer=False,
    )

    t1 = QuestionTemplate.objects.create(
        canonical_key="ag_s3_test_001",
        game_id="hot_seat",
        prompt_kind="hot_seat",
        maturity_bucket="adult",
        primary_mood="savage",
        intensity=4,
        targeting_type="INDIVIDUAL",
        canonical_hash="h_s3_test_001",
        review_status=ReviewStatus.DRAFT,
        lifecycle_state=LifecycleState.HUMAN_REVIEW_PENDING,
    )
    QuestionLocalization.objects.create(
        template=t1, locale="en", prompt_text="{player_name}, roast your own worst habit."
    )

    t2 = QuestionTemplate.objects.create(
        canonical_key="ag_s3_test_002",
        game_id="this_or_that",
        prompt_kind="binary",
        maturity_bucket="normal",
        primary_mood="funny",
        intensity=1,
        targeting_type="ALL_PLAYERS",
        canonical_hash="h_s3_test_002",
        review_status=ReviewStatus.DRAFT,
        lifecycle_state=LifecycleState.HUMAN_REVIEW_PENDING,
    )
    QuestionLocalization.objects.create(template=t2, locale="en", prompt_text="Chai or cold coffee?")

    # Regular user MUST be blocked from draft playtest pool and review endpoints
    c_reg = APIClient()
    c_reg.force_authenticate(user=regular)
    assert c_reg.get("/api/v1/admin/templates/playtest/").status_code == 403
    assert c_reg.post("/api/v1/admin/templates/batch-review/", {"template_ids": [str(t1.id)], "decision": "approved"}, format="json").status_code == 403

    # Reviewer can filter by game, mood, maturity_bucket, intensity
    c_rev = APIClient()
    c_rev.force_authenticate(user=reviewer)
    filtered = c_rev.get("/api/v1/admin/templates/?status=draft&game_id=hot_seat&primary_mood=savage&maturity_bucket=adult&intensity=4")
    assert filtered.status_code == 200
    assert [row["canonical_key"] for row in filtered.data] == ["ag_s3_test_001"]

    feedback_path = "/api/v1/playtesting/feedback/"
    feedback = {"template_id": str(t1.id), "entertainment_answers": {"entertaining": True, "confusing": False}}
    assert c_reg.post(feedback_path, feedback, format="json").status_code == 404
    assert c_rev.post(feedback_path, feedback, format="json").status_code == 201
    quality = c_rev.get("/api/v1/admin/quality-overview/").json()["playtesting_summary"]
    assert quality["entertainment_answers"] == {
        "entertaining": {"yes": 1, "no": 0},
        "confusing": {"yes": 0, "no": 1},
    }

    # Rewrite saves updated English and moves to in_review / revision_required
    rw = c_rev.post(
        f"/api/v1/admin/templates/{t1.id}/review/",
        {
            "decision": "rewrite",
            "notes": "Sharpen the punchline",
            "en": "{player_name}, expose the habit your friends roast you for every weekend.",
            "hinglish": "{player_name}, apni woh aadat bataiye jiske liye dost har weekend taang kheenchtein hain.",
        },
        format="json",
    )
    assert rw.status_code == 200
    t1.refresh_from_db()
    assert t1.review_status == ReviewStatus.IN_REVIEW
    assert t1.lifecycle_state == LifecycleState.REVISION_REQUIRED

    # Reject Devanagari inside rewrite copy
    bad_rw = c_rev.post(
        f"/api/v1/admin/templates/{t1.id}/review/",
        {"decision": "rewrite", "en": "{player_name}, हिंदी allowed nahi"},
        format="json",
    )
    assert bad_rw.status_code == 400

    # History endpoint returns persistent audit record
    hist = c_rev.get(f"/api/v1/admin/templates/{t1.id}/history/")
    assert hist.status_code == 200
    assert len(hist.data["reviews"]) == 1
    assert hist.data["reviews"][0]["decision"] == "in_review"
    assert hist.data["reviews"][0]["notes"] == "Sharpen the punchline"

    # Draft playtest endpoint exposes ONLY draft/in_review items to reviewers
    pt = c_rev.get("/api/v1/admin/templates/playtest/?maturity_bucket=adult")
    assert pt.status_code == 200
    assert len(pt.data["items"]) == 1
    assert pt.data["items"][0]["canonical_key"] == "ag_s3_test_001"
    assert pt.data["items"][0]["is_draft_playtest"] is True

    # Batch review approves multiple templates atomically with audit trail
    batch = c_rev.post(
        "/api/v1/admin/templates/batch-review/",
        {"template_ids": [str(t1.id), str(t2.id)], "decision": "approved", "notes": "Playtest passed"},
        format="json",
    )
    assert batch.status_code == 200
    assert batch.data["updated_count"] == 2
    t1.refresh_from_db()
    t2.refresh_from_db()
    assert t1.review_status == ReviewStatus.APPROVED
    assert t2.review_status == ReviewStatus.APPROVED
    assert ContentReview.objects.filter(template=t1).count() == 2

@pytest.mark.django_db
def test_facilitated_playtest_uses_owned_group_boundaries_and_never_approves():
    from apps.groups.models import GroupMembership, SavedGroup
    from apps.players.models import PlayerProfile

    reviewer = User.objects.create_user(username="group_reviewer", is_reviewer=True)
    outsider = User.objects.create_user(username="other_reviewer", is_reviewer=True)
    group = SavedGroup.objects.create(owner=reviewer, name="Table", default_config={"maturity_mode": "adult"})
    for seat, name in enumerate(("Mira", "Sam")):
        profile = PlayerProfile.objects.create(
            owner=reviewer, display_name=name, age=12,
            comfort_boundaries={"max_intensity": 2, "excluded_topics": ["snacks"]},
        )
        GroupMembership.objects.create(group=group, player=profile, sort_order=seat)

    for index, extra in enumerate((
        {}, {"maturity_bucket": "adult"}, {"privacy_level": "private_handoff"},
        {"intensity": 5}, {"topic_tags": ["snacks"]},
        {"targeting_type": "PAIR", "allowed_relationships": ["partners"]},
    )):
        template = QuestionTemplate.objects.create(
            **({"game_id": "this_or_that", "prompt_kind": "binary",
                "canonical_key": f"group_test_{index}", "canonical_hash": f"group_hash_{index}",
                "maturity_bucket": "normal", "intensity": 1,
                "review_status": ReviewStatus.DRAFT} | extra),
        )
        QuestionLocalization.objects.create(
            template=template, locale="en", prompt_text="{player_name}, cake or fruit?",
            options_localized=["Cake", "Fruit"],
        )

    client = APIClient()
    client.force_authenticate(user=outsider)
    url = f"/api/v1/admin/templates/playtest/?group_id={group.id}"
    assert client.get(url).status_code == 404
    client.force_authenticate(user=reviewer)
    response = client.get(url)
    assert response.status_code == 200
    assert response.data["mode"] == "facilitated_group"
    assert [card["canonical_key"] for card in response.data["items"]] == ["group_test_0"]
    card = response.data["items"][0]
    assert card["localizations"]["en"] in {"Mira, cake or fruit?", "Sam, cake or fruit?"}
    assert card["options"]["en"] == ["Cake", "Fruit"]
    assert QuestionTemplate.objects.filter(review_status=ReviewStatus.DRAFT).count() == 6
