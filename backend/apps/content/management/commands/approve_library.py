"""Approve draft cards in bulk, under a named reviewer, with every safety check and a way back.

    python manage.py approve_library --reviewer NAME                         # dry run + sample to read
    python manage.py approve_library --reviewer NAME --category teen --sample 60
    python manage.py approve_library --reviewer NAME --commit --confirm 4797  # the count the dry run printed
    python manage.py approve_library --reviewer NAME --revoke BATCH --commit  # put a batch back to draft

Only drafts are touched. A card that fails any check stays a draft and is listed. Each approval writes a
ContentReview row naming the reviewer and the batch, so the decision is on record and can be undone.
"""

from __future__ import annotations

import random
from datetime import datetime, timezone

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from apps.accounts.models import UserAccount
from apps.content.eligibility import FAMILY_RELATIONSHIPS, is_family_sensitive
from apps.content.models import (
    ContentReview,
    LifecycleState,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.validators import game_shape_problem, screen_template_content
from apps.moderation.models import ContentReport, ReportStatus

CATEGORIES = ("normal", "teen", "adult", "couples", "all")
CHUNK = 500


def problem_with(card: QuestionTemplate) -> str:
    """Why a card must not be activated, or an empty string. The same rules the importer enforces."""
    localization = next((x for x in card.localizations.all() if x.locale == "en" and not x.is_archived), None)
    if localization is None:
        return "no English text"
    text, options = localization.prompt_text, localization.options_localized or []
    screen = screen_template_content(
        text, maturity_bucket=card.maturity_bucket, mood_tags=card.mood_tags, game_id=card.game_id,
        prompt_kind=card.prompt_kind, allowed_relationships=card.allowed_relationships,
        physical_contact_type=card.physical_contact_type, targeting_type=card.targeting_type, options=options,
    )
    if not screen.passed:
        return screen.reasons[0]
    shape = game_shape_problem(card.game_id, text, options)
    if shape:
        return shape
    sensitive = is_family_sensitive(
        content_pack=card.content_pack, primary_mood=card.primary_mood, mood_tags=card.mood_tags,
        adult_category=card.adult_category, romantic_contact=card.romantic_contact,
        physical_contact_type=card.physical_contact_type, texts=[text, *options],
    )
    if sensitive and not FAMILY_RELATIONSHIPS <= set(card.prohibited_relationships or []):
        return "romantic or contact card that family members could receive"
    if card.maturity_bucket != "adult" and (
            card.romantic_contact or card.primary_mood == "spicy" or card.physical_contact_type != "none"):
        return "adult-only content outside the adult age group"
    if card.physical_contact_type != "none" and not card.requires_mutual_willingness:
        return "contact card without mutual consent"
    return ""


class Command(BaseCommand):
    help = "Approve draft cards in bulk under a named reviewer, or undo such a batch."

    def add_arguments(self, parser):
        parser.add_argument("--reviewer", required=True, help="username or email of a reviewer or staff account")
        parser.add_argument("--category", choices=CATEGORIES, default="all")
        parser.add_argument("--game", help="only this game id")
        parser.add_argument("--sample", type=int, default=25, help="cards to print for reading (dry run)")
        parser.add_argument("--commit", action="store_true")
        parser.add_argument("--confirm", type=int, help="number of cards the dry run said it would approve")
        parser.add_argument("--revoke", metavar="BATCH", help="return the cards of this batch to draft")

    def handle(self, *args, **options):
        name = options["reviewer"]
        reviewer = UserAccount.objects.filter(Q(username=name) | Q(email__iexact=name), is_active=True).first()
        if reviewer is None or not (reviewer.is_reviewer or reviewer.is_staff):
            raise CommandError(f"'{name}' is not an active reviewer or staff account.")
        if options["revoke"]:
            self.revoke(reviewer, options["revoke"], options["commit"])
        else:
            self.approve(reviewer, options)

    def approve(self, reviewer, options):
        cards = QuestionTemplate.objects.filter(review_status=ReviewStatus.DRAFT, is_synthetic=False,
                                                provenance__in=["agent", "curated"])
        category = options["category"]
        if category == "couples":
            cards = cards.filter(content_pack__contains="5k")
        elif category != "all":
            cards = cards.filter(maturity_bucket=category).exclude(content_pack__contains="5k")
        if options["game"]:
            cards = cards.filter(game_id=options["game"])

        reported = set(ContentReport.objects.filter(status=ReportStatus.OPEN, template__isnull=False)
                       .values_list("template_id", flat=True))
        in_use = set(QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED)
                     .values_list("canonical_hash", flat=True))
        good, skipped = [], []
        for card in cards.order_by("canonical_key").prefetch_related("localizations").iterator(chunk_size=CHUNK):
            reason = "has an open player report" if card.id in reported else problem_with(card)
            if not reason and card.canonical_hash in in_use:
                reason = "same wording as an approved card"
            if reason:
                skipped.append((card.canonical_key, reason))
            else:
                in_use.add(card.canonical_hash)
                good.append(card)

        self.stdout.write(f"{len(good):,} cards pass every check; {len(skipped):,} stay drafts.")
        for key, reason in skipped[:20]:
            self.stdout.write(f"  skipped {key}: {reason}")

        if not options["commit"]:
            for card in random.sample(good, min(options["sample"], len(good))):
                text = next(x.prompt_text for x in card.localizations.all() if x.locale == "en")
                self.stdout.write(f"  [{card.maturity_bucket} {card.game_id} {card.primary_mood}] {text}")
            self.stdout.write(f"Dry run. To approve, add: --commit --confirm {len(good)}")
            return
        if options["confirm"] != len(good):
            raise CommandError(f"--confirm must be {len(good)}, the number of cards that would be approved.")
        if not good:
            return

        batch = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        scope = category + (f", {options['game']}" if options["game"] else "")
        self.set_status(good, reviewer, ReviewStatus.APPROVED, LifecycleState.APPROVED,
                        f"bulk:{batch} approved by sample review ({scope})")
        self.stdout.write(self.style.SUCCESS(f"Approved {len(good):,} cards. Batch {batch}; undo with --revoke {batch}"))

    def revoke(self, reviewer, batch, commit):
        ids = ContentReview.objects.filter(
            decision=ReviewStatus.APPROVED, notes__startswith=f"bulk:{batch}").values_list("template_id", flat=True)
        cards = list(QuestionTemplate.objects.filter(id__in=ids, review_status=ReviewStatus.APPROVED))
        self.stdout.write(f"{len(cards):,} cards from batch {batch} are still approved.")
        if commit and cards:
            self.set_status(cards, reviewer, ReviewStatus.DRAFT, LifecycleState.HUMAN_REVIEW_PENDING,
                            f"revoke:{batch}")
            self.stdout.write(self.style.SUCCESS("Returned to draft."))

    def set_status(self, cards, reviewer, review_status, lifecycle_state, note):
        with transaction.atomic():
            for start in range(0, len(cards), CHUNK):
                ids = [card.id for card in cards[start: start + CHUNK]]
                QuestionTemplate.objects.filter(id__in=ids).update(
                    review_status=review_status, lifecycle_state=lifecycle_state)
                QuestionLocalization.objects.filter(template_id__in=ids, locale="en", is_archived=False).update(
                    review_status=review_status)
                ContentReview.objects.bulk_create(
                    [ContentReview(template_id=i, reviewer=reviewer, decision=review_status, notes=note)
                     for i in ids])
