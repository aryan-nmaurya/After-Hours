import uuid

import pytest
from django.core.management import CommandError, call_command

from apps.accounts.models import UserAccount
from apps.content.models import (
    ContentReview,
    LifecycleState,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.moderation.models import ContentReport

pytestmark = pytest.mark.django_db


def card(text, **fields):
    values = {
        "canonical_key": f"t_{uuid.uuid4().hex[:12]}", "game_id": "truth_or_dare", "prompt_kind": "truth",
        "maturity_bucket": "teen", "primary_mood": "funny", "mood_tags": ["funny"],
        "allowed_relationships": ["any"], "canonical_hash": uuid.uuid4().hex, "provenance": "agent",
        "review_status": ReviewStatus.DRAFT, "lifecycle_state": LifecycleState.HUMAN_REVIEW_PENDING,
    } | fields
    template = QuestionTemplate.objects.create(**values)
    QuestionLocalization.objects.create(template=template, locale="en", prompt_text=text,
                                        review_status=ReviewStatus.DRAFT)
    return template


@pytest.fixture
def reviewer():
    return UserAccount.objects.create_user(username="reviewer", password="x-test-only-1", is_reviewer=True)


def status(template):
    template.refresh_from_db()
    return template.review_status, template.localizations.get().review_status


def test_dry_run_changes_nothing(reviewer):
    good = card("What small thing always makes you laugh?")
    call_command("approve_library", reviewer="reviewer")
    assert status(good) == (ReviewStatus.DRAFT, ReviewStatus.DRAFT)
    assert not ContentReview.objects.exists()


def test_commit_needs_the_exact_count(reviewer):
    good = card("What small thing always makes you laugh?")
    with pytest.raises(CommandError):
        call_command("approve_library", reviewer="reviewer", commit=True, confirm=7)
    assert status(good)[0] == ReviewStatus.DRAFT


def test_approves_safe_cards_records_who_and_can_be_revoked(reviewer):
    good = card("What small thing always makes you laugh?")
    family_leak = card("Who here would you like to kiss?", maturity_bucket="adult", primary_mood="romantic",
                       mood_tags=["romantic"])
    reported = card("What song do you sing badly on purpose?")
    ContentReport.objects.create(template=reported, reason="not fun")

    call_command("approve_library", reviewer="reviewer", commit=True, confirm=1)

    assert status(good) == (ReviewStatus.APPROVED, ReviewStatus.APPROVED)
    assert status(family_leak)[0] == ReviewStatus.DRAFT
    assert status(reported)[0] == ReviewStatus.DRAFT
    record = ContentReview.objects.get()
    assert record.reviewer == reviewer and record.notes.startswith("bulk:")

    batch = record.notes.split()[0].removeprefix("bulk:")
    call_command("approve_library", reviewer="reviewer", revoke=batch, commit=True)
    assert status(good) == (ReviewStatus.DRAFT, ReviewStatus.DRAFT)
    assert ContentReview.objects.filter(notes=f"revoke:{batch}").count() == 1


def test_only_reviewers_may_approve():
    UserAccount.objects.create_user(username="player", password="x-test-only-1")
    with pytest.raises(CommandError):
        call_command("approve_library", reviewer="player")
