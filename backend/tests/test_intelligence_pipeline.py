import json

import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.models import QuestionTemplate, ReviewStatus
from apps.intelligence.gateway import GeminiGateway, GeminiUnavailableError
from apps.intelligence.models import AIUsageLog, GenerationJob
from apps.intelligence.pipeline import run_generation_batch
from apps.intelligence.schemas import GeneratedPromptBatch, GeneratedPromptItem


@pytest.mark.django_db
def test_gateway_handles_missing_key_budget_and_circuit_breaker():
    gw = GeminiGateway(api_key="", daily_budget=100, failure_threshold=2)
    with pytest.raises(GeminiUnavailableError):
        gw.generate_batch(
            game_id="truth_or_dare",
            prompt_kind="truth",
            maturity_bucket="normal",
            batch_size=5,
        )

    # Budget check
    gw_budget = GeminiGateway(api_key="fake-key", daily_budget=10, failure_threshold=2)
    AIUsageLog.objects.create(
        model_name="gemini-2.5-flash",
        prompt_tokens=8,
        completion_tokens=5,
        total_tokens=13,
        success=True,
    )
    with pytest.raises(GeminiUnavailableError, match="budget"):
        gw_budget.generate_batch(
            game_id="truth_or_dare",
            prompt_kind="truth",
            maturity_bucket="normal",
            batch_size=5,
        )


@pytest.mark.django_db
def test_resumable_generation_pipeline_quarantines_drafts_and_filters_unsafe_and_duplicates():
    class FakeGateway:
        def __init__(self):
            self.calls = 0

        def generate_batch(self, **kwargs):
            self.calls += 1
            if self.calls > 1:
                return GeneratedPromptBatch(items=[])
            return GeneratedPromptBatch(
                items=[
                    GeneratedPromptItem(
                        en="What is the funniest childhood snack combo you secretly still love?",
                        hi="बचपन का सबसे मज़ेदार स्नैक कॉम्बो कौन सा है जो आपको आज भी पसंद है?",
                        hinglish="Bachpan ka sabse funny snack combo kaunsa hai jo aapko aaj bhi pasand hai?",
                        mood_tags=["funny", "nostalgic"],
                        intensity=1,
                        allowed_relationships=["any"],
                    ),
                    # Exact/near duplicate of item 1
                    GeneratedPromptItem(
                        en="What is the funniest childhood snack combo you still secretly love?",
                        hi="बचपन का सबसे मज़ेदार स्नैक कॉम्बो कौन सा है?",
                        hinglish="Bachpan ka sabse funny snack combo kaunsa hai?",
                        mood_tags=["funny"],
                        intensity=1,
                        allowed_relationships=["any"],
                    ),
                    # Unsafe alcohol dare
                    GeneratedPromptItem(
                        en="Chug a full glass of vodka and reveal your phone password.",
                        hi="वोदका पिएं और पासवर्ड बताएं।",
                        hinglish="Vodka chug karo aur password batao.",
                        mood_tags=["chaotic"],
                        intensity=5,
                        allowed_relationships=["friends"],
                    ),
                ]
            )

    job = GenerationJob.objects.create(
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket="normal",
        target_count=5,
        batch_size=3,
    )
    updated_job = run_generation_batch(job, gateway=FakeGateway())
    assert updated_job.status == "completed"
    assert updated_job.created_drafts_count == 1
    assert updated_job.duplicate_count == 1
    assert updated_job.rejected_count == 1

    created = QuestionTemplate.objects.get(game_id="truth_or_dare", provenance="gemini")
    # Quarantine rule: NEVER auto-approved!
    assert created.review_status == ReviewStatus.DRAFT


@pytest.mark.django_db
def test_admin_coverage_matrix_and_reviewer_approval_permissions():
    regular = APIClient()
    regular.get("/api/v1/auth/me/")
    assert regular.get("/api/v1/admin/coverage-matrix/").status_code == 403

    reviewer_user = UserAccount.objects.create_user(
        username="reviewer@afterhours.test",
        email="reviewer@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    rev_client = APIClient()
    rev_client.force_authenticate(user=reviewer_user)

    matrix = rev_client.get("/api/v1/admin/coverage-matrix/")
    assert matrix.status_code == 200
    assert matrix.json()["targets"]["total"] == 12000
    assert matrix.json()["targets"]["localized_total"] == 12000
    assert matrix.json()["targets"]["expansion_5k"]["total"] == 3000
    assert matrix.json()["targets"]["combined"]["total"] == 15000
    assert matrix.json()["targets"]["combined"]["localized_total"] == 15000

    intel = rev_client.get("/api/v1/admin/retrieval-metrics/")
    assert intel.status_code == 200
    assert "retrieval_metrics" in intel.json()
    assert regular.get("/api/v1/admin/retrieval-metrics/").status_code == 403


@pytest.mark.django_db
def test_cross_language_dedup_partner_swap_placeholder_safety_and_jsonl_export(tmp_path):
    class PilotReliabilityFakeGateway:
        def __init__(self):
            self.calls = 0

        def generate_batch(self, **kwargs):
            self.calls += 1
            if self.calls > 1:
                return GeneratedPromptBatch(items=[])
            return GeneratedPromptBatch(
                items=[
                    # Valid item 1
                    GeneratedPromptItem(
                        en="Which secret movie snack do you smuggle into every theater trip?",
                        hinglish="Har movie trip par kaunsa snack chupke se theater mein le jaate ho?",
                        mood_tags=["funny", "mysterious"],
                        primary_mood="funny",
                        intensity=1,
                        targeting_type="INDIVIDUAL",
                        allowed_relationships=["any"],
                    ),
                    # Cross-language Hinglish near-duplicate despite reworded English
                    GeneratedPromptItem(
                        en="Reveal the candy or snack you hide inside your bag at cinemas.",
                        hinglish="Har movie trip par kaunsa snack chupke se theater mein le jaate ho?",
                        mood_tags=["funny"],
                        primary_mood="funny",
                        intensity=1,
                        targeting_type="INDIVIDUAL",
                        allowed_relationships=["any"],
                    ),
                    # Partner-swap dare must be rejected!
                    GeneratedPromptItem(
                        en="Both couples must switch partners and kiss on the cheek.",
                        hinglish="Dono couples partner switch karo aur cheek par kiss do.",
                        mood_tags=["chaotic"],
                        primary_mood="chaotic",
                        intensity=4,
                        targeting_type="COUPLE_VS_COUPLE",
                        allowed_relationships=["partners", "spouses"],
                        physical_contact_type="forehead_cheek_kiss",
                        romantic_contact=True,
                        requires_mutual_willingness=True,
                    ),
                    # Placeholder <-> targeting_type mismatch must be rejected!
                    GeneratedPromptItem(
                        en="Explain what {couple_2_player_1} hid in the fridge.",
                        hinglish="{couple_2_player_1} ne fridge mein kya chhupaya?",
                        mood_tags=["funny"],
                        primary_mood="funny",
                        intensity=2,
                        targeting_type="INDIVIDUAL",
                        allowed_relationships=["any"],
                    ),
                ]
            )

    job = GenerationJob.objects.create(
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket="adult",
        target_count=4,
        batch_size=4,
    )
    updated = run_generation_batch(job, gateway=PilotReliabilityFakeGateway())
    assert updated.created_drafts_count == 1
    assert updated.duplicate_count == 1
    assert updated.rejected_count == 2
    assert QuestionTemplate.objects.filter(provenance="gemini", review_status=ReviewStatus.APPROVED).count() == 0

    out_jsonl = tmp_path / "pilot.jsonl"
    call_command("export_generated_jsonl", output=str(out_jsonl))
    lines = out_jsonl.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    parsed = json.loads(lines[0])
    assert set(parsed["localizations"].keys()) == {"en"}
    assert parsed["review_status"] == "draft"
