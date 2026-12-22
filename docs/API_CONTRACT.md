# After Hours — API Contract (`/api/v1`)

Session and player responses retain `locale` and `preferred_locale` as English compatibility fields. Older client requests may still send them. They have no effect on prompt selection. A saved group configuration that supplies a locale is stored as English. Offline result sync writes English session metadata.

The playtest feedback endpoint accepts a template ID and an optional subset of the six boolean `entertainment_answers` fields, described in the studio and [editorial guidelines](QUESTION_QUALITY_SCORING_RUBRIC.md). Draft responses require reviewer access. Aggregate reporting counts only submitted answers per question.


All endpoints return JSON and use structured errors:
```json
{
  "error": {
    "code": "REVISION_CONFLICT",
    "message": "Session state has changed; reload snapshot.",
    "details": {}
  }
}
```
Auth: HttpOnly session cookie (`ah_session`) + CSRF header (`X-CSRFToken`) for browser mutations, or scoped `X-Room-Participant-Token` for joined room players.

## Endpoints

### Workspace & Auth (`/api/v1/auth/`)
- `GET /me/` — Current account (auto-provisions guest workspace if absent) & CSRF bootstrap.
- `POST /register/`, `POST /login/`, `POST /logout/`, `POST /export/`, `DELETE /account/`.

### Players & Relationships (`/api/v1/players/`, `/api/v1/relationships/`)
- `GET/POST /players/`, `GET/PATCH/DELETE /players/{id}/`
- `GET /relationships/`, `POST /relationships/bulk/` (upsert pairwise reciprocal/directional relationships).

### Groups & Games (`/api/v1/groups/`, `/api/v1/games/`)
- `GET/POST /groups/`, `GET/PATCH/DELETE /groups/{id}/`
- `GET /games/` — Returns all 12+ game definitions, min players, device modes, and live approved prompt pool counts.

### Sessions & Gameplay (`/api/v1/sessions/`)
- `GET/POST /sessions/` (creates `DRAFT` with autosave; `PATCH /sessions/{id}/` updates setup steps with `state_revision`)
- `POST /sessions/{id}/validate-eligibility/` — Computes eligible games & disabled reasons for current players/mode.
- `POST /sessions/{id}/start/` — Locks safety snapshot, validates rules, transitions `DRAFT/READY -> ACTIVE`, creates round 1.
- `GET /sessions/{id}/` — Authoritative public-safe session + current round snapshot.
- `POST /sessions/{id}/actions/` — Submit game action (`{action_type, actor_id, payload, expected_revision, idempotency_key}`).
- `POST /sessions/{id}/skip/` — Penalty-free skip & advance.
- `POST /sessions/{id}/pause/`, `POST /sessions/{id}/resume/`, `POST /sessions/{id}/finish/`, `POST /sessions/{id}/replay/`.
- `GET /history/` — Completed/paused/active sessions (never exposes private confessions).

### Multiplayer Rooms (`/api/v1/rooms/`)
- `POST /rooms/` (attach expiring room code to session), `POST /rooms/join/`, `GET /rooms/{code}/`, `POST /rooms/{code}/ready/`.
- WebSocket: `ws/rooms/{code}/` — Events: `snapshot`, `participant_joined`, `participant_left`, `round_presented`, `vote_progress`, `round_revealed`, `timer_updated`, `session_paused`, `session_completed`.

### Admin, Content & Moderation (`/api/v1/admin/`, `/api/v1/reports/`)
- `POST /reports/` — Player flags unsafe/broken prompt during gameplay.
- `GET /admin/coverage-matrix/` — Quota matrix (`game × maturity × locale` approved vs target).
- `GET/POST /admin/generation-jobs/` — Trigger/resume Gemini batch generation jobs (or inspect status).
- `GET /admin/templates/`, `POST /admin/templates/{id}/review/` (`approve|reject|retire`), `POST /admin/templates/bulk-review/`.
- `GET /admin/reports/`, `POST /admin/reports/{id}/resolve/`.
- `GET /api/schema/` — OpenAPI 3.0 schema.
