# After Hours — Production Readiness Audit

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

**Audit Date:** 2026-12-18  
**Scope:** End-to-end audit of `backend/`, `frontend/`, `infra/`, `content/`, and `docs/` against `MASTER_IMPLEMENTATION_PLAN.md` v1.1 and all enhancement specs.

## 1. Confirmed Issues Found & Fixed During Phase A Audit

| # | Area | Finding | Resolution Implemented & Verified |
|---|---|---|---|
| 1 | **WebSocket Auth & Broadcasts** | `RoomConsumer` accepted unauthenticated WS connections, never sent initial `snapshot`, and `apply_round_action` / `pause` / `resume` / `finish` / `RoomJoinView` did not push room events. | Implemented token/`?display=1` validation on `RoomConsumer.connect()`, initial `snapshot` push, UUID-safe JSON serialization (`JSONEncoder`), and `broadcast_room_event()` across session/room mutations (`test_websocket_room_auth_and_snapshot`). |
| 2 | **Multi-Device Participant Actions** | Joined players on `/room/[code]` could view state but had no endpoint to submit actions without host session cookies. | Added `POST /api/v1/rooms/{code}/actions/` bound strictly to `participant.session_player_id` (`test_multiplayer_participant_room_action_and_synthetic_isolation`) and wired `frontend/app/room/[code]/page.tsx` to WebSockets + actions. |
| 3 | **Mobile Authentication Gap** | Only cookie+CSRF `SessionAuthentication` existed, blocking stateless Flutter iOS/Android apps. | Implemented HS256 `JWTBearerAuthentication` with rotating `RefreshTokenRecord` (`POST /api/v1/auth/token/`, `/refresh/`, `/revoke/`) supporting guest & registered mobile flows (`test_mobile_jwt_issue_refresh_rotation_and_revoke`). |
| 4 | **Offline Gameplay Sync** | No backend endpoint existed to sync completed offline rounds/exposures. | Added idempotent `POST /api/v1/sessions/sync-offline/` keyed by `(owner, client_session_id)` (`test_offline_gameplay_sync_is_idempotent`). |
| 5 | **Synthetic Benchmark Isolation** | Synthetic 25K benchmark rows needed mathematical isolation from production pools and coverage metrics. | Added `is_synthetic` flag on `QuestionTemplate`, updated `idx_approved_retrieval` partial index condition, and filtered `is_synthetic=False` in retrieval, library, and coverage APIs. |
| 6 | **Gemini Spending Limits & Cluster Tools** | Token limit existed without USD cap, cost estimator, or cluster merge UI/API. | Added `apps/intelligence/estimator.py`, `GEMINI_MAX_DAILY_USD` enforcement in `GeminiGateway`, `GET /api/v1/admin/generation-estimate/`, and `POST /api/v1/admin/clusters/resolve/`. |
| 7 | **Index Sort Plan** | `ORDER BY exposure_count, id` triggered a temp B-tree sort in `EXPLAIN QUERY PLAN`. | Added covering partial index `idx_approved_ordered_pool` on `(game_id, exposure_count, id) WHERE review_status='approved' AND is_synthetic=False`. |

## 2. Remaining Production Blockers (Honest Status)
1. **Docker / Live PostgreSQL 16 + Redis 7 Verification:** Docker Desktop Linux Engine (`//./pipe/dockerDesktopLinuxEngine`) was unavailable in this headless Windows session. PostgreSQL 16 `EXPLAIN (ANALYZE, BUFFERS)` and container-capped Redis 7 throughput remain **unmeasured until run on a live Docker/Linux host**.
2. **25,000-Template / 50,000-Localization Generation & Review:** Full paid generation awaits quality-yield optimization and explicit budget approval. Active library uses `en` + `hinglish` only (standalone `hi` rows archived). Only `53` curated templates (`106` active EN+Hinglish entries) are approved production content; Pilot V1 (`120`) and Pilot V2 (`301`) remain non-approved until quality gates & human playtesting pass.
3. **Legal & Compliance Review:** Jurisdiction-specific age-assurance copy and data retention durations await legal review prior to public launch.
