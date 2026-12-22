# After Hours — Testing Strategy

## 1. Backend Verification (`pytest`)
- **Relationship & Multi-Couple Targeting:** 1 couple in mixed group, 2 couples in 4-player group, 2 couples + 2 friends in 6-player group, 3+ couples, siblings + couples + friends simultaneously, unconfirmed pairs, lip-kissing challenge isolation.
- **Mood Orchestration & Unpredictability:** All 13 moods (`funny`, `reckless`, `savage`, `romantic`, `spicy`, `awkward`, `deep`, `chaotic`, `competitive`, `wholesome`, `nostalgic`, `icebreaker`, `mysterious`), all 6 `game × mood_mode` combinations (`single|mix|surprise`), wave intensity curve, cooldowns, `spicy` adult lock, dangerous/abusive prompt screener, mid-session mood changes preserving exposures, and seeded determinism.
- **Security & Concurrency:** WS token leak rejection (`4400`), `display=1` authorization (`403`), expired room checks, cross-account isolation, atomic `AIBudgetLedger` daily caps, offline sync tampering rejection, and `expected_revision` `409` conflict checks.
- **Retrieval, Caching & Anti-Repetition:** Zero exact/semantic/translated repeats across 100+ round simulations, Redis cache hit/eviction recovery, 4-tier historical novelty ranking, pool exhaustion ladder, `declined` contact filtering, minor mid-session join invalidation, and latency/query-count benchmarks.
- **Integration Tests:** Full DRF API flows (workspace bootstrap, profiles, bulk relationships, groups, setup wizard, start, play, skip, pause, resume, replay, deletion cascade, mocked Gemini gateway circuit breaker & budget cap, resumable batch generation job).

## 2. Frontend Verification (`vitest` + `tsc` + `Playwright`)
- **Unit / Parity (`vitest`):** TypeScript offline game engines tested against identical `docs/games/parity_vectors.json`, setup wizard validation, state stores.
- **E2E & Responsive (`playwright`):** Full user journeys across viewports `320×568`, `375×812`, `390×844`, `768×1024`, `1024×768`, `1440×900`, `1920×1080` verifying zero horizontal overflow, keyboard navigation, accessibility semantics, pass-the-phone play across games, skip/pause/resume/replay, and theme toggle.
