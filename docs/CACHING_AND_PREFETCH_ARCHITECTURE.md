# After Hours — Caching and Prefetch Architecture

## 1. Redis Candidate Pools & Upcoming Buffers
- **Candidate Pool Key:** `ah:pool:{session_id}:{game_slug}` — stores compact JSON of eligible `template_id` values + lightweight ranking metadata (`intensity`, `targeting_type`, `min_pairs`, `mood_tags`, `cluster_id`), never duplicating full localization strings.
- **Shared Config Pools:** Equivalent safety/eligibility fingerprints (`ah:cfgpool:{fingerprint}`) may be reused safely across sessions before session-specific exposure subtraction.
- **Upcoming Buffer Key:** `ah:buffer:{session_id}` — holds `10–20` pre-selected, unexposed candidate IDs per session.
- **Exposure & Declined Sets:** `ah:exp_tpl:{session_id}`, `ah:exp_cls:{session_id}`, `ah:declined:{session_id}` for O(1) membership checks.

## 2. Prefetch & Invalidation Rules
- When `len(buffer) < 5` (low-water mark), replenish synchronously with bounded DB lookup (`< 30ms`) or asynchronously via Celery without blocking round transitions.
- Prefetched buffer items are **never** marked presented until committed inside `GameRound` + `QuestionExposure`.
- Any roster, relationship, boundary, game selection, or maturity mode change immediately invalidates `ah:pool:{session_id}:*` and `ah:buffer:{session_id}` and triggers clean reconstruction.

## 3. Cache Failure / Restart Resilience
If Redis restarts or keys evict, `QuestionRetrievalEngine` transparently reconstructs exposed IDs, exposed clusters, and candidate pools from PostgreSQL (`GameRound`, `QuestionExposure`, `QuestionTemplate`) with zero duplicate leakage.
