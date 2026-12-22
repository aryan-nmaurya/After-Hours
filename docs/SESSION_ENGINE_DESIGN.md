# After Hours — Session Engine Design

## 1. Session & Round State Machines
- **Session Lifecycle:** `DRAFT -> READY -> ACTIVE <-> PAUSED -> COMPLETED | ABANDONED`
- **Round Lifecycle:** `SELECTING -> PRESENTED -> COLLECTING -> REVEAL -> COMPLETED | SKIPPED`
  (Games without a multi-player collection step skip `COLLECTING` directly to `REVEAL` or `COMPLETED`.)

## 2. Player & Couple Fairness + Intensity Progression
- Track individual `turn_count`, `targeted_count`, and per-couple `couple_exposure_counts` in `session.engine_state`, choosing least-served players and couples fairly without back-to-back repeats.
- Internal intensity progresses gradually (`1 -> 2 -> 3 -> 4 -> 5`) across session rounds while strictly respecting age ceilings and private boundaries.
- Adding a minor or updating boundaries mid-session immediately invalidates Redis candidate pools/buffers and safely downgrades maturity mode.

## 3. Game & Mood Modes (Independent Configuration)
- **Game Rotation Modes:** `single`, `sequential`, `random`, `weighted`, `manual`.
- **Mood Modes (`single` | `mix` | `surprise`):** Configured independently of game selection (`MoodOrchestrationEngine`); mid-session updates via `POST /api/v1/sessions/{id}/moods/` invalidate candidate pools while keeping `QuestionExposure` intact. No upcoming mood sequences are exposed in public snapshots.

## 4. Determinism, Resume & Replay
- Every mutation validates `expected_revision == session.state_revision` and checks `idempotency_key` before writing inside a database transaction (`transaction.atomic()`).
- **Resume** restores exact `ACTIVE` or `PAUSED` round state; re-validates participant ages/boundaries on resume (safety restrictions override historical snapshots).
- **Replay** clones configuration & players into a brand-new `GameSession` (preserving immutable historical records).
