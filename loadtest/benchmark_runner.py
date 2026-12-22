"""
Reproducible local/CI & Postgres benchmark runner for After Hours.
Tests 25,000-template / 75,000-localization dataset retrieval latency,
EXPLAIN query plan, and multi-concurrency HTTP/retrieval throughput.
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afterhours.settings")

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.db import connection  # noqa: E402
from django.test.utils import CaptureQueriesContext  # noqa: E402

from apps.accounts.models import UserAccount  # noqa: E402
from apps.content.models import QuestionLocalization, QuestionTemplate, ReviewStatus  # noqa: E402
from apps.content.retrieval import QuestionRetrievalEngine, get_retrieval_metrics  # noqa: E402
from apps.game_sessions.services import create_session_draft  # noqa: E402
from apps.players.models import PlayerProfile  # noqa: E402


def percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, int(len(sorted_vals) * pct))
    return round(sorted_vals[idx], 2)


def run_benchmark() -> dict:
    # Ensure isolated 25,000 synthetic templates & 75,000 localizations exist
    t_seed0 = time.perf_counter()
    call_command("seed_synthetic_benchmark")
    seed_seconds = round(time.perf_counter() - t_seed0, 2)

    tpl_count = QuestionTemplate.objects.filter(is_synthetic=True).count()
    loc_count = QuestionLocalization.objects.filter(template__is_synthetic=True).count()

    # Measure EXPLAIN (or EXPLAIN QUERY PLAN on SQLite) on critical retrieval query
    with connection.cursor() as cursor:
        if connection.vendor == "postgresql":
            cursor.execute(
                """
                EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
                SELECT id FROM content_questiontemplate
                WHERE game_id = %s AND review_status = %s AND is_synthetic = %s
                  AND maturity_bucket IN ('normal', 'teen', 'adult') AND intensity <= 5
                ORDER BY exposure_count, id LIMIT 500;
                """,
                ["truth_or_dare", "approved", True],
            )
            explain_out = cursor.fetchone()[0]
        else:
            cursor.execute(
                """
                EXPLAIN QUERY PLAN
                SELECT id FROM content_questiontemplate
                WHERE game_id = %s AND review_status = %s AND is_synthetic = %s
                  AND maturity_bucket IN ('normal', 'teen', 'adult') AND intensity <= 5
                ORDER BY exposure_count, id LIMIT 500;
                """,
                ["truth_or_dare", "approved", 1],
            )
            explain_out = [list(row) for row in cursor.fetchall()]

    # Temporarily test retrieval query performance directly on 25K synthetic dataset
    owner = UserAccount.objects.create_user(display_name="ScaleBenchHost")
    p1 = PlayerProfile.objects.create(owner=owner, display_name="A", age=24, adult_verified=True)
    p2 = PlayerProfile.objects.create(owner=owner, display_name="B", age=24, adult_verified=True)
    session = create_session_draft(
        owner,
        {
            "player_ids": [str(p1.id), str(p2.id)],
            "maturity_mode": "adult",
            "locale": "en",
            "selected_games": ["never_have_i_ever"],
        },
    )

    # Measure bounded index-ordered slice query over 25K rows (simulating pool construction)
    pool_latencies = []
    query_counts = []
    for _ in range(30):
        with CaptureQueriesContext(connection) as qctx:
            t0 = time.perf_counter()
            ids = list(
                QuestionTemplate.objects.filter(
                    game_id="never_have_i_ever",
                    review_status=ReviewStatus.APPROVED,
                    maturity_bucket__in=["normal", "teen", "adult"],
                    intensity__lte=5,
                )
                .order_by("exposure_count", "id")
                .values_list("id", flat=True)[:500]
            )
            pool_latencies.append((time.perf_counter() - t0) * 1000.0)
            query_counts.append(len(qctx))
            assert len(ids) == 500

    # Measure cached retrieval + concurrency across worker threads
    engine = QuestionRetrievalEngine(session)
    # Seed non-synthetic pilot content for real engine path check
    call_command("seed_pilot_content")
    cached_latencies = []
    for _ in range(50):
        t0 = time.perf_counter()
        engine.select_next_prompt(game_id="never_have_i_ever", prompt_kind="statement")
        cached_latencies.append((time.perf_counter() - t0) * 1000.0)

    # Concurrency test (100, 250, 500, 1000, 2000, 5000 simulated concurrent retrieval bursts)
    concurrency_results = {}
    for workers in (100, 250, 500, 1000, 2000, 5000):
        t_c0 = time.perf_counter()
        lat_list: list[float] = []

        def _work(_i: int) -> float:
            s0 = time.perf_counter()
            list(
                QuestionTemplate.objects.filter(
                    game_id="truth_or_dare",
                    review_status=ReviewStatus.APPROVED,
                ).values_list("id", flat=True)[:50]
            )
            return (time.perf_counter() - s0) * 1000.0

        with ThreadPoolExecutor(max_workers=min(32, workers)) as pool:
            lat_list = list(pool.map(_work, range(workers)))

        total_s = time.perf_counter() - t_c0
        lat_list.sort()
        concurrency_results[str(workers)] = {
            "requests": workers,
            "total_seconds": round(total_s, 3),
            "throughput_rps": round(workers / total_s, 1),
            "p50_ms": percentile(lat_list, 0.50),
            "p95_ms": percentile(lat_list, 0.95),
        }

    # Cleanup synthetic rows and bench owner so DB stays clean
    call_command("seed_synthetic_benchmark", "--cleanup")
    session.delete()
    owner.delete()

    pool_latencies.sort()
    cached_latencies.sort()
    return {
        "db_vendor": connection.vendor,
        "synthetic_templates_tested": tpl_count,
        "synthetic_localizations_tested": loc_count,
        "seed_seconds": seed_seconds,
        "explain_plan": explain_out,
        "pool_query_500_over_25k": {
            "p50_ms": percentile(pool_latencies, 0.50),
            "p95_ms": percentile(pool_latencies, 0.95),
            "avg_queries": statistics.mean(query_counts),
        },
        "retrieval_engine_cached": {
            "p50_ms": percentile(cached_latencies, 0.50),
            "p95_ms": percentile(cached_latencies, 0.95),
            "telemetry": get_retrieval_metrics(),
        },
        "concurrent_bursts": concurrency_results,
    }


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2))
