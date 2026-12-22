# After Hours — Mobile Application Architecture (Flutter iOS & Android Ready)

## 1. Unified Single-Backend Architecture
After Hours uses **one shared Django + DRF + Channels backend** for both the Next.js Web/PWA client and future Flutter Android/iOS apps. No duplicate mobile backend or separate game engine is required.

## 2. Mobile Authentication & Session Recovery
- **JWT Bearer Auth:** `POST /api/v1/auth/token/` issues short-lived HS256 `access_token` (30 min) + rotating `refresh_token` (30 days) backed by `RefreshTokenRecord` (`jti_hash` revocation & replay rejection).
- **Zero-Friction Guest Onboarding:** Mobile clients call `POST /api/v1/auth/token/` with `{"guest": true, "display_name": "..."}` and later upgrade seamlessly via `POST /api/v1/auth/register/` while carrying `Authorization: Bearer <access_token>` (no browser cookies or CSRF tokens required).
- **Device Recovery:** Any authenticated mobile device recovers shared `PlayerProfile`, `PlayerRelationship`, `SavedGroup`, `History`, and active/paused `GameSession` snapshots from `/api/v1/*`.

## 3. Shared Game Engine & Offline Sync
- All 12 core games share identical state-machine contracts defined in `docs/games/parity_vectors.json`.
- Flutter implements the deterministic offline classic state machine in Dart verified against the exact same `parity_vectors.json` file used by Python (`pytest`) and TypeScript (`vitest`).
- Completed offline classic sessions sync idempotently via `POST /api/v1/sessions/sync-offline/` keyed by `client_session_id` (UUID).

## 4. Real-Time Multiplayer Protocol
- WebSocket URL: `wss://<host>/ws/rooms/{code}/?token=<participant_token>` (or `?display=1` for TV).
- Initial server frame on connect: `{"type": "snapshot", "payload": {"code": "...", "session": {...}}}`.
- Subsequent events: `participant_joined`, `participant_ready`, `round_presented`, `vote_progress`, `round_revealed`, `session_paused`, `session_completed`.
- Room actions: `POST /api/v1/rooms/{code}/actions/` with `X-Room-Participant-Token` header and `idempotency_key` + `expected_revision`.
