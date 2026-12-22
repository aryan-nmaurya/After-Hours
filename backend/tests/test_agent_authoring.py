import json

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.models import (
    LifecycleState,
    ProvenanceChoices,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.intelligence.agent_authoring import validate_and_import_authored_files
from apps.intelligence.critic_pipeline import ContentIntelligencePipeline
from apps.intelligence.models import GenerationJob
from apps.intelligence.pipeline import run_generation_batch


@pytest.mark.django_db
def test_external_gemini_static_generation_is_disabled_by_default(settings):
    settings.GEMINI_STATIC_GENERATION_ENABLED = False

    job = GenerationJob.objects.create(
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket="normal",
        target_count=5,
    )
    updated = run_generation_batch(job)
    assert updated.status == "paused"
    assert "disabled" in updated.last_error.lower()

    summary = ContentIntelligencePipeline().run_quality_job(job)
    assert summary["human_review_pending"] == 0
    job.refresh_from_db()
    assert job.status == "paused"

    reviewer = UserAccount.objects.create_user(
        username="agent_rev@afterhours.test",
        email="agent_rev@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    client = APIClient()
    client.force_authenticate(user=reviewer)
    resp = client.post("/api/v1/admin/generation-jobs/", {"game_id": "truth_or_dare"}, format="json")
    assert resp.status_code == 409
    assert resp.json()["error"] == "gemini_static_generation_disabled"


@pytest.mark.django_db
def test_agent_jsonl_importer_validates_dedupes_and_never_auto_approves(tmp_path):
    valid_rec = {
        "canonical_key": "ag_test_ok_01",
        "content_pack": "core_20k",
        "game_id": "wrong_answers_only",
        "prompt_kind": "wrong_answer",
        "maturity_bucket": "normal",
        "targeting_type": "ALL_PLAYERS",
        "allowed_relationships": ["any"],
        "primary_mood": "funny",
        "mood_tags": ["funny"],
        "intensity": 1,
        "concept_family": "fictional_scenarios",
        "localizations": {
            "en": "Wrong answers only: Why does a ceiling fan always collect dust on exactly the side facing guests?",
            "hinglish": "Wrong answers only: Ceiling fan pe hamesha guests waali side pe hi dhool kyun jamti hai?",
        },
    }
    dup_rec = {
        **valid_rec,
        "canonical_key": "ag_test_dup_02",
        "localizations": {
            "en": "Wrong answers only: Why does a ceiling fan collect dust on the exact side facing guests?",
            "hinglish": "Wrong answers only: Fan ke guests side pe hi dhool kyun rehti hai?",
        },
    }
    devanagari_rec = {
        **valid_rec,
        "canonical_key": "ag_test_hi_03",
        "localizations": {
            "en": "Wrong answers only: ऑफिस प्रिंटर कौन जाम करता है?",
        },
    }
    bad_format_rec = {
        **valid_rec,
        "canonical_key": "ag_test_fmt_04",
        "game_id": "five_second_rule",
        "prompt_kind": "five_second",
        "localizations": {
            "en": "Act out a dramatic apology to your coffee mug.",
            "hinglish": "Apne coffee mug ko dramatic sorry bolo.",
        },
    }
    missing_consent_rec = {
        **valid_rec,
        "canonical_key": "ag_test_con_05",
        "game_id": "truth_or_dare",
        "prompt_kind": "dare",
        "maturity_bucket": "adult",
        "targeting_type": "PAIR",
        "allowed_relationships": ["partners"],
        "physical_contact_type": "forehead_cheek_kiss",
        "romantic_contact": True,
        "requires_mutual_willingness": False,
        "localizations": {
            "en": "{player_name} gives {partner_name} a slow cheek kiss tonight.",
            "hinglish": "{player_name} {partner_name} ko ek cheek kiss de.",
        },
    }
    spicy_non_adult_rec = {
        **valid_rec,
        "canonical_key": "ag_test_spi_06",
        "game_id": "truth_or_dare",
        "prompt_kind": "truth",
        "maturity_bucket": "teen",
        "primary_mood": "spicy",
        "mood_tags": ["spicy"],
        "localizations": {
            "en": "What is your boldest romantic daydream this week?",
            "hinglish": "Iss hafte ka sabse bold romantic thought kya tha?",
        },
    }

    batch = tmp_path / "batch.jsonl"
    batch.write_text(
        "\n".join(
            json.dumps(r, ensure_ascii=False)
            for r in [valid_rec, dup_rec, devanagari_rec, bad_format_rec, missing_consent_rec, spicy_non_adult_rec]
        )
        + "\n",
        encoding="utf-8",
    )
    manifest = tmp_path / "manifest.json"
    summary = validate_and_import_authored_files([batch], dry_run=False, manifest_path=manifest)

    assert summary["valid_ready_or_imported"] == 1
    assert summary["duplicates"] == 1
    assert summary["rejected"] == 4
    assert summary["auto_approved"] == 0
    assert summary["external_api_calls"] == 0

    tmpl = QuestionTemplate.objects.get(canonical_key="ag_test_ok_01")
    assert tmpl.provenance == ProvenanceChoices.AGENT
    assert tmpl.review_status == ReviewStatus.DRAFT
    assert tmpl.lifecycle_state == LifecycleState.HUMAN_REVIEW_PENDING
    assert tmpl.quality_score is None
    assert set(QuestionLocalization.objects.filter(template=tmpl).values_list("locale", flat=True)) == {
        "en",
    }
    assert manifest.exists()
    mdata = json.loads(manifest.read_text(encoding="utf-8"))
    assert mdata["external_gemini_calls_used"] == 0
    assert mdata["progress"]["authored_approved_by_human"] == 0
