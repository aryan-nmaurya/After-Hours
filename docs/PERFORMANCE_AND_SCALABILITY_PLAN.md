# After Hours — Performance and Scalability Plan

## 1. Measurable Targets
- Cached candidate retrieval: `5–30 ms`
- Server-side question selection & validation: `p95 < 100 ms`
- Next-round API response: `p95 < 200 ms`
- Session candidate pool preparation: `p95 < 1 s`
- Same-session master template & known semantic cluster repetition: `0`
- Ordinary library-backed gameplay external model API calls: `0`

## 2. Indexing Strategy (PostgreSQL)
- Partial composite index on approved active templates: `(game_id, maturity_bucket, targeting_type, intensity) WHERE review_status = 'approved'`.
- Cluster & hash indexes: `canonical_hash` (unique), `semantic_cluster_id`, `content_pack`.
- Postgres GIN indexes on `mood_tags`, `topic_tags`, `allowed_relationships`, `prohibited_relationships` (deployed conditionally on PostgreSQL via `GinIndex` migrations).
- Exposure indexes: `(session_id, template_id)` unique partial constraint, `(player_id, exposed_at)`, `(session_id, cluster_id)`.
- Zero `ORDER BY RANDOM()` full-table scans; bounded index-ordered fetch + in-memory weighted sampling over candidate scores.

## 3. Benchmarking Methodology
Representative benchmark harness (`backend/tests/test_retrieval_benchmark.py`) tests synthetic 25,000-row / high-cardinality retrieval latency, query count (`assertNumQueries`), cache hit rate, Redis-eviction recovery, and 500-round zero-repetition simulations. Production load testing targets 100, 500, 1,000, and 5,000 concurrent players.
