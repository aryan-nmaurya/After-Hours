# After Hours — Master Implementation Plan Gap & Consistency Review

**Product Name:** After Hours (replaces working name *PlotTwist* in `MASTER_IMPLEMENTATION_PLAN.md`)  
**Review Date:** 2026-12-18

## 1. Identified Gaps, Ambiguities & Resolutions

| # | Area | Finding in Master Plan | Resolution Adopted |
|---|---|---|---|
| 1 | **Brand Name** | Working name *PlotTwist* in header | Officially **After Hours** across UI, PWA manifest, docs, and metadata. |
| 2 | **Guest Continuity vs Ownership** | Section 1 requires no mandatory account for casual guests, while Section 5 assigns `owner` to `PlayerProfile` and `SavedGroup`. | Support signed anonymous workspace sessions (`is_guest_workspace=True`) via HttpOnly cookie + optional local IndexedDB storage. Account signup/login seamlessly adopts the guest workspace into an authenticated `UserAccount`. |
| 3 | **Truth or Dare Quota Row** | Section 6 table lists 13 rows (`Truth` 3,000 + `Dare` 3,000 + 11 games = 20,000) for 12 games. | `truth_or_dare` is 1 `GameDefinition` / `GameEngine` with `prompt_kind` in `{truth, dare}` (`3,000` truth + `3,000` dare = `6,000` templates). |
| 4 | **Adult Mode vs Teen-Exclusive Content** | Section 8 states Adult sessions have up to 20K candidates and can use compatible teen-safe content, but not prompts intended exclusively for minors. | Enforce `minimum_age <= min(participant.age)` AND `(maximum_age_if_applicable IS NULL OR max(participant.age) <= maximum_age_if_applicable)`. E.g. `friendship_test` (`300` Normal, `300` Teen, `0` Adult) remains playable for adults via age-compatible Normal/Teen prompts. |
| 5 | **Pass-the-Phone Privacy** | Multi-player secret-input games (`Two Truths and a Lie`, `Friendship Test`, private `Most Likely To` / `Never Have I Ever`) lack explicit phone-handoff UI specs in Section 6. | Introduce a standardized **Privacy Handoff Gate** (`handoff_required` UI state) before private input/vote turns so prior inputs are masked during device pass. |
| 6 | **Offline Engine Parity** | Section 7 requires offline deterministic local engines with parity tests alongside the authoritative backend engine. | Define a canonical JSON action/state contract (`GAME_ENGINE_SPECIFICATION.md`) and shared cross-language parity test vectors tested by both `pytest` (Python) and `vitest` (TypeScript). |
| 7 | **20K/60K Content Gate Without Live Key** | Environment has no `GEMINI_API_KEY` at build time; Section 17 forbids counting drafts or mocks as approved content. | Build the complete resumable Gemini pipeline, Pydantic validators, semantic deduplicator, safety screener, and Admin Review UI; verify with mocked/dry-run integration tests and seed rich multi-locale pilot fixtures. Mark the 20K/60K approved quota in `IMPLEMENTATION_STATUS.md` as **pending live API generation & human review**. |
| 8 | **Local DB Flexibility** | Postgres & Redis are containerized via Docker Compose; Windows host lacks native `psql`/`redis-server`. | Default Docker Compose to PostgreSQL 16 + Redis 7, while supporting `DATABASE_URL` (PostgreSQL or SQLite) and in-memory/locmem cache fallback for fast isolated test runs. |
