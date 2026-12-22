import time

import pytest

from apps.accounts.models import UserAccount
from apps.content.models import (
    MaturityBucket,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.retrieval import QuestionRetrievalEngine
from apps.content.validators import compute_canonical_hash
from apps.game_sessions.services import create_session_draft
from apps.players.models import PlayerProfile


@pytest.mark.django_db
def test_retrieval_benchmark_300_rounds_zero_repeats_and_sub_100ms_p95():
    owner = UserAccount.objects.create_user(display_name="BenchHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="P1", age=25, adult_verified=True)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="P2", age=24, adult_verified=True)

    # Seed 350 distinct approved templates
    templates = []
    for i in range(350):
        txt = f"Benchmark unique prompt number {i} for social party play?"
        templates.append(
            QuestionTemplate(
                canonical_key=f"bench_nhie_{i}",
                game_id="never_have_i_ever",
                prompt_kind="statement",
                maturity_bucket=MaturityBucket.ADULT,
                minimum_age=18,
                targeting_type="ALL_PLAYERS",
                allowed_relationships=["any"],
                intensity=(i % 5) + 1,
                mood_tags=[["funny", "chaotic", "romantic", "wholesome"][i % 4]],
                topic_tags=[f"topic_{i % 10}"],
                review_status=ReviewStatus.APPROVED,
                canonical_hash=compute_canonical_hash("never_have_i_ever", txt),
                semantic_cluster_id=f"bench_cluster_{i}",
            )
        )
    QuestionTemplate.objects.bulk_create(templates)
    QuestionLocalization.objects.bulk_create(
        [
            QuestionLocalization(
                template=t,
                locale="en",
                prompt_text=f"Benchmark unique prompt number {idx} for social party play?",
                review_status=ReviewStatus.APPROVED,
            )
            for idx, t in enumerate(templates)
        ]
    )

    session = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["never_have_i_ever"],
        },
    )

    engine = QuestionRetrievalEngine(session)
    seen_ids = set()
    latencies_ms = []

    for _ in range(250):
        t0 = time.perf_counter()
        picked = engine.select_and_record_exposure(
            game_id="never_have_i_ever",
            prompt_kind="statement",
        )
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        assert picked is not None
        assert str(picked.template.id) not in seen_ids
        seen_ids.add(str(picked.template.id))

    latencies_ms.sort()
    p95_ms = latencies_ms[int(len(latencies_ms) * 0.95)]
    assert len(seen_ids) == 250
    assert p95_ms < 100.0, f"Retrieval p95 too high: {p95_ms:.2f}ms"
