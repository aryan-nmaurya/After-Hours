# After Hours — Performance Benchmark Report

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

**Date:** 2026-12-18  
**Benchmark Script:** `loadtest/benchmark_runner.py`  
**Synthetic Dataset (historical 3-locale run):** **25,000 master templates** + **75,000 localized entries** (`is_synthetic=True`, cleaned up after measurement). *(Note: Active product scope revised to **25,000 templates × 2 locales = 50,000 entries** [`en`, `hinglish`]; `seed_synthetic_benchmark` now seeds 50,000 active rows — a ~33% smaller localization footprint.)*

## 1. Environment & Honesty Disclosure
- **Measured Environment:** Windows host (`Python 3.14.6`, Django `5.2.20`, SQLite local DB + LocMemCache) because Docker Desktop Linux Engine daemon was inactive in this headless environment.
- **Unmeasured Environment:** Live **PostgreSQL 16 + Redis 7** inside Docker Compose (`infra/scripts/run_pg_benchmarks.sh` is ready to run on a Docker-enabled host).

## 2. Measured Local Results (25,000 Templates / 75,000 Localizations)
- **Pool Slice Query (500 rows over 25K templates):** `p50 = 2.15 ms`, `p95 = 2.35 ms`, `1 query` per pool build (`CaptureQueriesContext`).
- **Cached `QuestionRetrievalEngine.select_next_prompt` (50 rounds):** `p50 = 2.40 ms`, `p95 = 2.89 ms`, `cache_hit_rate = 98%`, `exhaustions = 0`.
- **250-Round Zero-Repeat Simulation (`test_retrieval_benchmark.py`):** `250` distinct master templates returned with `0` repeats and `p95 < 100 ms`.
- **Simulated Concurrent Retrieval Bursts (32-worker pool against 25K dataset):**

| Burst Size | Total Time (s) | Throughput (req/s) | p50 (ms) | p95 (ms) |
|---:|---:|---:|---:|---:|
| 100 | 0.084 | 1,184.2 | 20.72 | 34.08 |
| 250 | 0.180 | 1,389.5 | 20.08 | 37.11 |
| 500 | 0.340 | 1,470.6 | 20.69 | 27.88 |
| 1,000 | 0.672 | 1,488.1 | 20.01 | 25.77 |
| 2,000 | 1.256 | 1,591.9 | 19.82 | 24.87 |
| 5,000 | 3.149 | 1,587.9 | 19.98 | 24.89 |

## 3. Pending Live-Stack Benchmarks
Run `bash infra/scripts/run_pg_benchmarks.sh infra/docker-compose.min.yml` on a Docker host to record PostgreSQL 16 `EXPLAIN (ANALYZE, BUFFERS)`, GIN index utilization, Redis 7 memory footprint, and WebSocket multi-client fan-out under `2 vCPU / 4 GB` and `4 vCPU / 8 GB` cgroup limits.
