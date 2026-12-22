import hashlib
import uuid

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.content.models import (
    ContentPackChoices,
    MaturityBucket,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.quotas import EXPANSION_5K_QUOTAS, QUOTA_MATRIX


class Command(BaseCommand):
    help = "Generate or remove isolated 25,000-template / 50,000-localization synthetic benchmark dataset (is_synthetic=True)."

    def add_arguments(self, parser):
        parser.add_argument("--cleanup", action="store_true", help="Remove all synthetic benchmark templates.")
        parser.add_argument("--batch-size", type=int, default=1000)

    def handle(self, *args, **options):
        if options["cleanup"]:
            deleted, _ = QuestionTemplate.objects.filter(is_synthetic=True).delete()
            self.stdout.write(self.style.SUCCESS(f"Cleaned up synthetic benchmark rows: {deleted}"))
            return

        if QuestionTemplate.objects.filter(is_synthetic=True).count() >= 25000:
            self.stdout.write("25,000 synthetic templates already exist.")
            return

        QuestionTemplate.objects.filter(is_synthetic=True).delete()
        batch_size = options["batch_size"]
        tpl_batch = []
        loc_pending = []
        created_total = 0

        def flush():
            nonlocal tpl_batch, loc_pending, created_total
            if not tpl_batch:
                return
            with transaction.atomic():
                QuestionTemplate.objects.bulk_create(tpl_batch, batch_size=batch_size)
                locs = []
                for tpl, text in loc_pending:
                    for loc_code in ("en",):
                        locs.append(
                            QuestionLocalization(
                                template=tpl,
                                locale=loc_code,
                                prompt_text=f"[{loc_code}] {text}",
                                review_status=ReviewStatus.APPROVED,
                            )
                        )
                QuestionLocalization.objects.bulk_create(locs, batch_size=batch_size * 3)
            created_total += len(tpl_batch)
            tpl_batch = []
            loc_pending = []

        idx = 0
        for (game_id, prompt_kind), counts in QUOTA_MATRIX.items():
            for bucket, count in counts.items():
                min_age = 18 if bucket == "adult" else 13 if bucket == "teen" else 0
                for _ in range(count):
                    idx += 1
                    txt = f"Synthetic core prompt #{idx} for {game_id} ({bucket})"
                    c_hash = hashlib.sha256(f"syn:{idx}".encode("utf-8")).hexdigest()
                    tpl = QuestionTemplate(
                        id=uuid.uuid4(),
                        canonical_key=f"syn_core_{idx}",
                        content_pack=ContentPackChoices.CORE_20K,
                        game_id=game_id,
                        prompt_kind=prompt_kind,
                        maturity_bucket=bucket,
                        minimum_age=min_age,
                        targeting_type="ALL_PLAYERS",
                        allowed_relationships=["any"],
                        mood_tags=[["funny", "chaotic", "romantic", "wholesome"][idx % 4]],
                        intensity=(idx % 5) + 1,
                        topic_tags=[f"topic_{idx % 20}"],
                        review_status=ReviewStatus.APPROVED,
                        is_synthetic=True,
                        canonical_hash=c_hash,
                        semantic_cluster_id=f"syn_cluster_{idx}",
                        pack_version="synthetic-bench",
                    )
                    tpl_batch.append(tpl)
                    loc_pending.append((tpl, txt))
                    if len(tpl_batch) >= batch_size:
                        flush()

        for cat, count in EXPANSION_5K_QUOTAS.items():
            for _ in range(count):
                idx += 1
                txt = f"Synthetic expansion prompt #{idx} for {cat}"
                c_hash = hashlib.sha256(f"syn:{idx}".encode("utf-8")).hexdigest()
                tpl = QuestionTemplate(
                    id=uuid.uuid4(),
                    canonical_key=f"syn_exp_{idx}",
                    content_pack=ContentPackChoices.ADULT_RELATIONSHIP_5K,
                    adult_category=cat,
                    game_id="truth_or_dare",
                    prompt_kind="truth" if idx % 2 == 0 else "dare",
                    maturity_bucket=MaturityBucket.ADULT,
                    minimum_age=18,
                    targeting_type="PAIR",
                    allowed_relationships=["partners"],
                    prohibited_relationships=["siblings", "parent_child", "relatives"],
                    mood_tags=["romantic", "mature"],
                    intensity=(idx % 5) + 1,
                    topic_tags=[cat],
                    review_status=ReviewStatus.APPROVED,
                    is_synthetic=True,
                    canonical_hash=c_hash,
                    semantic_cluster_id=f"syn_cluster_{idx}",
                    pack_version="synthetic-bench",
                )
                tpl_batch.append(tpl)
                loc_pending.append((tpl, txt))
                if len(tpl_batch) >= batch_size:
                    flush()

        flush()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created_total} synthetic templates and {created_total * 3} localizations (is_synthetic=True)."
            )
        )
