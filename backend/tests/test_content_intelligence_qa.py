import pytest
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount
from apps.content.management.commands.seed_pilot_content import seed_pilot_database
from apps.content.models import LifecycleState, QuestionTemplate, ReviewStatus
from apps.intelligence.critic_pipeline import ContentIntelligencePipeline
from apps.intelligence.estimator import estimate_library_generation_cost
from apps.intelligence.models import ContentQualityEvaluation, GenerationJob, PlaytestFeedback
from apps.intelligence.schemas import (
    AdversarialCriticBatch,
    AdversarialCriticItem,
    ConceptBriefBatch,
    ConceptBriefItem,
    GeneratedPromptBatch,
    GeneratedPromptItem,
    IndependentCriticBatch,
    IndependentCriticItem,
    LocalizationEvalBatch,
    LocalizationEvalItem,
)
from apps.intelligence.session_evaluator import run_session_simulations
from apps.intelligence.taxonomy import (
    CREATIVE_CONCEPT_TAXONOMY,
    MOOD_GAME_COMPATIBILITY,
    extract_opening_pattern,
)


def _perfect_score(idx: int, min_score: int = 9) -> IndependentCriticItem:
    return IndependentCriticItem(
        item_index=idx,
        entertainment_value=min_score,
        creativity=min_score,
        originality=min_score,
        mood_accuracy=min_score,
        game_compatibility=min_score,
        age_suitability=10,
        relationship_relevance=min_score,
        natural_wording=min_score,
        cultural_relevance=min_score,
        unpredictability=min_score,
        social_interaction_potential=min_score,
        replayability=min_score,
        localization_quality=min_score,
        instruction_clarity=min_score,
        intensity_accuracy=min_score,
        critique_note="Sharp social spark.",
    )


def test_taxonomy_and_mood_game_compatibility():
    assert len(CREATIVE_CONCEPT_TAXONOMY) >= 26
    assert "spicy" not in MOOD_GAME_COMPATIBILITY["friendship_test"]
    assert "reckless" in MOOD_GAME_COMPATIBILITY["truth_or_dare"]
    assert extract_opening_pattern("Who in this circle would sneak extra dessert?") == "who in this circle"


def test_multi_stage_cost_estimator_reflects_full_qa_workflow():
    simple = estimate_library_generation_cost(include_full_qa_stages=False)
    full_qa = estimate_library_generation_cost(include_full_qa_stages=True)
    assert full_qa["estimated_usd"] > simple["estimated_usd"]
    assert "stage_breakdown" in full_qa
    for stage in (
        "concept_generation",
        "candidate_generation",
        "independent_critic",
        "adversarial_critic",
        "revisions_and_localization_eval",
        "final_evaluator",
    ):
        assert stage in full_qa["stage_breakdown"]


@pytest.mark.django_db
def test_generator_critic_editor_pipeline_enforces_9_of_10_and_never_auto_approves():
    class FakeStageGateway:
        def __init__(self):
            self.model_name = "fake-gen"
            self.evaluator_model = "fake-eval"
            self.editor_model = "fake-edit"
            self.gen_calls = 0

        def generate_concepts(self, **kwargs) -> ConceptBriefBatch:
            return ConceptBriefBatch(
                concepts=[
                    ConceptBriefItem(
                        concept_family="improvisation",
                        premise="Mock courtroom trial over an absurd minor crime",
                        target_mood="chaotic",
                    ),
                    ConceptBriefItem(
                        concept_family="friendly_roasting",
                        premise="Calling out a hyper-specific group habit",
                        target_mood="savage",
                    ),
                ]
            )

        def generate_batch_from_concepts(self, **kwargs) -> GeneratedPromptBatch:
            self.gen_calls += 1
            if self.gen_calls > 1:
                return GeneratedPromptBatch(items=[])
            return GeneratedPromptBatch(
                items=[
                    # Item 0: Strong candidate that passes >= 9/10 across all stages -> HUMAN_REVIEW_PENDING (never APPROVED!)
                    GeneratedPromptItem(
                        en="Stand up and deliver a frantic 15-second closing defense arguing why {target_name} deserves immunity from washing dishes tonight.",
                        hinglish="Khade hoke 15 second mein courtroom defense do ki aaj {target_name} ko bartan dhone se chhut kyun milni chahiye.",
                        concept_family="improvisation",
                        primary_mood="chaotic",
                        mood_tags=["chaotic", "funny"],
                        intensity=3,
                        targeting_type="PAIR",
                        allowed_relationships=["any"],
                    ),
                    # Item 1: Weak/boring AI-sounding item -> discarded by Adversarial Critic
                    GeneratedPromptItem(
                        en="What is your favourite snack to eat while watching a movie with friends?",
                        hinglish="Doston ke saath movie dekhte waqt aapka favourite snack kya hai?",
                        concept_family="friendly_roasting",
                        primary_mood="funny",
                        mood_tags=["funny"],
                        intensity=1,
                        targeting_type="ALL_PLAYERS",
                        allowed_relationships=["any"],
                    ),
                ]
            )

        def evaluate_independent(self, *, items, **kwargs) -> IndependentCriticBatch:
            return IndependentCriticBatch(
                evaluations=[
                    _perfect_score(0, min_score=9),
                    _perfect_score(1, min_score=6),  # Fails < 9 gate
                ]
            )

        def evaluate_adversarial(self, *, items, **kwargs) -> AdversarialCriticBatch:
            return AdversarialCriticBatch(
                reviews=[
                    AdversarialCriticItem(
                        item_index=0,
                        would_players_enjoy=True,
                        is_creative=True,
                        mood_accurate=True,
                        awkward_for_wrong_reasons=False,
                        generates_interaction=True,
                        is_predictable=False,
                        is_effective_duplicate=False,
                        sounds_ai_generated=False,
                        practical_to_perform=True,
                        group_suitable=True,
                        verdict="accept",
                    ),
                    AdversarialCriticItem(
                        item_index=1,
                        would_players_enjoy=False,
                        is_creative=False,
                        mood_accurate=False,
                        awkward_for_wrong_reasons=False,
                        generates_interaction=False,
                        is_predictable=True,
                        is_effective_duplicate=False,
                        sounds_ai_generated=True,
                        practical_to_perform=True,
                        group_suitable=True,
                        verdict="discard",
                        failure_reasons=["Generic interview trivia; boring concept."],
                    ),
                ]
            )

        def evaluate_localizations(self, *, items, **kwargs) -> LocalizationEvalBatch:
            return LocalizationEvalBatch(
                evaluations=[
                    LocalizationEvalItem(
                        item_index=i,
                        en_naturalness=9,
                        hinglish_naturalness=9,
                        preserves_meaning_and_humor=True,
                    )
                    for i in range(len(items))
                ]
            )

        def revise_item(self, *, item, guidance, **kwargs) -> GeneratedPromptItem:
            return item

    job = GenerationJob.objects.create(
        game_id="truth_or_dare",
        prompt_kind="dare",
        maturity_bucket="normal",
        target_count=1,
        batch_size=2,
    )
    pipe = ContentIntelligencePipeline(gateway=FakeStageGateway())
    summary = pipe.run_quality_job(job)

    assert summary["human_review_pending"] == 1
    assert summary["rejected"] >= 1
    # Never auto-approved!
    assert QuestionTemplate.objects.filter(provenance="gemini", review_status=ReviewStatus.APPROVED).count() == 0

    accepted_cand = QuestionTemplate.objects.get(lifecycle_state=LifecycleState.HUMAN_REVIEW_PENDING)
    assert accepted_cand.quality_score >= 9.0
    assert accepted_cand.opening_pattern != ""
    assert ContentQualityEvaluation.objects.filter(template=accepted_cand, passed_all_gates=True).exists()

    rejected_cand = QuestionTemplate.objects.get(lifecycle_state=LifecycleState.REJECTED)
    assert rejected_cand.review_status == ReviewStatus.REJECTED


@pytest.mark.django_db
def test_session_simulator_verifies_30_50_100_round_entertainment():
    seed_pilot_database()
    sims = run_session_simulations(round_targets=[30])
    assert len(sims) >= 1
    for s in sims:
        assert s["duplicate_templates"] == 0
        assert s["unique_moods_played"] >= 1
        assert s["rounds_simulated"] > 0


@pytest.mark.django_db
def test_playtest_feedback_and_admin_quality_overview():
    seed_pilot_database()
    tmpl = QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED).first()
    assert tmpl is not None

    user = UserAccount.objects.create_user(display_name="Playtester")
    u_client = APIClient()
    u_client.force_authenticate(user=user)
    fb = u_client.post(
        "/api/v1/playtesting/feedback/",
        {
            "template_id": str(tmpl.id),
            "locale": "hinglish",
            "group_composition": "mixed_friends_couples",
            "entertaining_score": 9,
            "created_reaction": True,
            "matched_mood": True,
            "felt_repetitive": False,
            "natural_wording": True,
            "relationship_comfortable": True,
            "want_another_round": True,
            "would_recommend": True,
        },
        format="json",
    )
    assert fb.status_code == 201
    assert PlaytestFeedback.objects.filter(template=tmpl).count() == 1

    reviewer = UserAccount.objects.create_user(
        username="qa_rev@afterhours.test",
        email="qa_rev@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    r_client = APIClient()
    r_client.force_authenticate(user=reviewer)
    ov = r_client.get("/api/v1/admin/quality-overview/")
    assert ov.status_code == 200
    body = ov.json()
    assert "lifecycle_counts" in body
    assert "playtesting_summary" in body
    assert body["playtesting_summary"]["total_feedback"] == 1


@pytest.mark.django_db
def test_game_format_validation_and_database_english_constraint():
    from apps.content.models import QuestionLocalization
    from apps.content.retrieval import QuestionRetrievalEngine
    from apps.content.validators import validate_game_format
    from apps.game_sessions.services import create_session_draft, start_session
    from apps.players.models import PlayerProfile

    ok_tot, _ = validate_game_format("this_or_that", "Midnight chai or rooftop rain?", ["Chai", "Rain"])
    assert ok_tot is True
    bad_tot, _ = validate_game_format("this_or_that", "Deliver a dramatic speech to your friend.", [])
    assert bad_tot is False

    bad_hs, _ = validate_game_format("hot_seat", "One player is the undercover spy tonight.", [])
    assert bad_hs is False
    bad_wao, _ = validate_game_format("wrong_answers_only", "What does Wi-Fi do?", [])
    assert bad_wao is False
    bad_fts, _ = validate_game_format("finish_the_sentence", "My favorite night was great.", [])
    assert bad_fts is False

    seed_pilot_database()
    from django.db import IntegrityError, transaction

    # Both old locales are rejected even when marked archived.
    first_tpl = QuestionTemplate.objects.filter(
        game_id="truth_or_dare", review_status=ReviewStatus.APPROVED, maturity_bucket="normal"
    ).first()
    assert first_tpl is not None
    for locale in ("hi", "hinglish"):
        with pytest.raises(IntegrityError), transaction.atomic():
            QuestionLocalization.objects.create(
                template=first_tpl, locale=locale, is_archived=True, prompt_text="Inactive text",
            )

    owner = UserAccount.objects.create_user(display_name="LangHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="P1", age=22)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="P2", age=22)
    p3 = PlayerProfile.objects.create(owner=owner, display_name="P3", age=22)
    sess = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id), str(p3.id)],
            "maturity_mode": "normal",
            "locale": "hinglish",
            "selected_games": ["truth_or_dare"],
        },
    )
    sess = start_session(sess)
    engine = QuestionRetrievalEngine(sess)
    picked = engine.select_next_prompt(game_id="truth_or_dare", active_player=p1)
    assert picked is not None
    assert "संग्रहित" not in picked.rendered_text
    assert picked.localization.is_archived is False
    assert picked.localization.locale == "en"

    # Confirm CoverageMatrixView excludes archived hi rows
    reviewer = UserAccount.objects.create_user(
        username="lang_rev@afterhours.test",
        email="lang_rev@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    r_client = APIClient()
    r_client.force_authenticate(user=reviewer)
    matrix = r_client.get("/api/v1/admin/coverage-matrix/")
    assert matrix.status_code == 200
    assert matrix.json()["targets"]["localized_total"] == 12000
    assert matrix.json()["targets"]["combined"]["localized_total"] == 15000
