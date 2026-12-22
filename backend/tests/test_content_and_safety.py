import pytest

from apps.accounts.models import UserAccount
from apps.content.models import (
    MaturityBucket,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.quotas import QUOTA_MATRIX, total_quota_summary
from apps.content.selector import render_prompt_text, select_eligible_template
from apps.content.validators import (
    compute_canonical_hash,
    compute_semantic_fingerprint,
    is_near_duplicate,
    screen_content_safety,
)
from apps.players.models import PlayerProfile
from apps.relationships.models import ConfirmationState, PlayerRelationship


def test_exact_quota_matrix_totals_match_master_plan():
    summary = total_quota_summary()
    assert summary["normal"] == 2400
    assert summary["teen"] == 4800
    assert summary["adult"] == 4800
    assert summary["total"] == 12000
    assert summary["localized_total"] == 12000
    assert QUOTA_MATRIX[("truth_or_dare", "truth")]["adult"] == 780
    assert QUOTA_MATRIX[("truth_or_dare", "dare")]["adult"] == 840
    assert QUOTA_MATRIX[("friendship_test", "preference")]["adult"] == 0


def test_safety_screener_blocks_harmful_and_unsafe_prompts():
    ok, reasons = screen_content_safety(
        game_id="truth_or_dare",
        prompt_kind="dare",
        maturity_bucket="teen",
        prompt_text="Do your best dramatic movie trailer voice for 10 seconds.",
        allowed_relationships=["any"],
    )
    assert ok is True
    assert reasons == []

    bad_dare, bad_reasons = screen_content_safety(
        game_id="truth_or_dare",
        prompt_kind="dare",
        maturity_bucket="adult",
        prompt_text="Chug two shots of vodka and share your phone banking password.",
        allowed_relationships=["friends"],
    )
    assert bad_dare is False
    assert len(bad_reasons) >= 1

    bad_rel, rel_reasons = screen_content_safety(
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket="adult",
        prompt_text="Kiss {target_name} on the cheek right now.",
        allowed_relationships=["siblings"],
    )
    assert bad_rel is False
    assert len(rel_reasons) >= 1


def test_semantic_deduplication_catches_paraphrase_and_slot_swaps():
    t1 = "Who is most likely to forget their own birthday party?"
    t2 = "Who is most likely to forget their own birthday?"
    t3 = "Name three things you always pack for a beach trip."

    h1 = compute_canonical_hash("most_likely_to", t1)
    h2 = compute_canonical_hash("most_likely_to", t2)
    assert h1 != h2

    fp1 = compute_semantic_fingerprint(t1)
    fp2 = compute_semantic_fingerprint(t2)
    fp3 = compute_semantic_fingerprint(t3)

    assert is_near_duplicate(fp1, fp2, t1, t2) is True
    assert is_near_duplicate(fp1, fp3, t1, t3) is False


@pytest.mark.django_db
def test_selector_enforces_quarantine_age_and_romantic_relationship_isolation():
    owner = UserAccount.objects.create_user(display_name="Tester")
    sibling_a = PlayerProfile.objects.create(owner=owner, display_name="Rohan", age=24, adult_verified=True)
    sibling_b = PlayerProfile.objects.create(owner=owner, display_name="Ananya", age=22, adult_verified=True)
    teen = PlayerProfile.objects.create(owner=owner, display_name="Kabir", age=16)

    PlayerRelationship.objects.create(
        owner=owner,
        player_a=sibling_a if str(sibling_a.id) < str(sibling_b.id) else sibling_b,
        player_b=sibling_b if str(sibling_a.id) < str(sibling_b.id) else sibling_a,
        label_a_to_b="siblings",
        label_b_to_a="siblings",
        confirmation_state=ConfirmationState.CONFIRMED,
    )

    # Draft template must never be selected
    draft_t = QuestionTemplate.objects.create(
        canonical_key="draft_tod_1",
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket=MaturityBucket.NORMAL,
        minimum_age=0,
        allowed_relationships=["any"],
        review_status=ReviewStatus.DRAFT,
        canonical_hash=compute_canonical_hash("truth_or_dare", "Draft only"),
    )
    QuestionLocalization.objects.create(
        template=draft_t, locale="en", prompt_text="Draft only", review_status=ReviewStatus.APPROVED
    )

    # Romantic adult template (must NEVER match siblings)
    romantic_t = QuestionTemplate.objects.create(
        canonical_key="romantic_tod_1",
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_bucket=MaturityBucket.ADULT,
        minimum_age=18,
        allowed_relationships=["partners", "spouses"],
        prohibited_relationships=["siblings", "parent_child", "relatives"],
        targeting_roles="pair",
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("truth_or_dare", "Romantic prompt {target_name}"),
    )
    QuestionLocalization.objects.create(
        template=romantic_t,
        locale="en",
        prompt_text="What is your favorite memory with {target_name}?",
        review_status=ReviewStatus.APPROVED,
    )

    # Minor-exclusive template (must NEVER match adults-only session)
    minor_only_t = QuestionTemplate.objects.create(
        canonical_key="minor_only_1",
        game_id="friendship_test",
        prompt_kind="preference",
        maturity_bucket=MaturityBucket.TEEN,
        minimum_age=13,
        maximum_age_if_applicable=17,
        allowed_relationships=["any"],
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("friendship_test", "Favorite high school period?"),
    )
    QuestionLocalization.objects.create(
        template=minor_only_t,
        locale="en",
        prompt_text="Favorite high school period?",
        review_status=ReviewStatus.APPROVED,
    )

    # Compatible normal friendship test template (adult session MAY use it)
    compat_t = QuestionTemplate.objects.create(
        canonical_key="compat_ft_1",
        game_id="friendship_test",
        prompt_kind="preference",
        maturity_bucket=MaturityBucket.NORMAL,
        minimum_age=0,
        maximum_age_if_applicable=None,
        allowed_relationships=["any"],
        review_status=ReviewStatus.APPROVED,
        canonical_hash=compute_canonical_hash("friendship_test", "Favorite weekend snack?"),
    )
    QuestionLocalization.objects.create(
        template=compat_t,
        locale="en",
        prompt_text="Favorite weekend snack?",
        review_status=ReviewStatus.APPROVED,
    )

    # Siblings in adult mode: draft and romantic must both be excluded -> None
    picked_tod = select_eligible_template(
        owner=owner,
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_mode="adult",
        locale="en",
        players=[sibling_a, sibling_b],
        active_player=sibling_a,
    )
    assert picked_tod is None

    # Adult session playing friendship_test skips minor-only and selects compatible Normal card
    picked_ft = select_eligible_template(
        owner=owner,
        game_id="friendship_test",
        prompt_kind="preference",
        maturity_mode="adult",
        locale="en",
        players=[sibling_a, sibling_b],
        active_player=sibling_a,
    )
    assert picked_ft is not None
    assert picked_ft.template.canonical_key == "compat_ft_1"

    # Mixed teen + adult group never selects adult prompt
    picked_teen = select_eligible_template(
        owner=owner,
        game_id="truth_or_dare",
        prompt_kind="truth",
        maturity_mode="teen",
        locale="en",
        players=[sibling_a, teen],
        active_player=teen,
    )
    assert picked_teen is None


def test_placeholder_rendering_escapes_html_injection():
    rendered = render_prompt_text(
        "Tell {player_name} and {target_name} a secret.",
        player_name="<script>alert(1)</script>",
        target_name="Aarav",
    )
    assert "<script>" not in rendered
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in rendered
    assert "Aarav" in rendered
