# After Hours — Cross-Platform API Contract (`/api/v1`)

**OpenAPI 3.0.3 Schema:** `docs/openapi.yaml` (generated via `drf-spectacular`).

## 1. Platform-Independent Authentication
| Client | Auth Mechanism | CSRF Required |
|---|---|---|
| Next.js Web / PWA | `ah_session` HttpOnly Cookie (`SessionAuthentication`) | Yes (`X-CSRFToken`) |
| Flutter iOS / Android | `Authorization: Bearer <access_token>` (`JWTBearerAuthentication`) | No |
| Joined Room Device | `X-Room-Participant-Token: <token>` | No (scoped room views) |

## 2. Mobile & Sync Endpoints
- `POST /api/v1/auth/token/` — Issue `{access_token, refresh_token, expires_in, user}` (supports `{"email", "password"}` or `{"guest": true}`).
- `POST /api/v1/auth/token/refresh/` — Rotate `refresh_token`; old token immediately revoked (`401` on replay).
- `POST /api/v1/auth/token/revoke/` — Revoke `refresh_token` on sign-out.
- `POST /api/v1/sessions/sync-offline/` — Idempotent offline classic session & exposure sync (`client_session_id`).
- `POST /api/v1/sessions/{id}/decline/` — Discreet physical-contact challenge decline without penalty.
- `POST /api/v1/sessions/{id}/moods/` — Adjust `mood_mode` (`single|mix|surprise`) and `selected_moods` mid-session without resetting `QuestionExposure`.
- `POST /api/v1/sessions/{id}/add-player/` — Dynamic mid-session player join with automatic minor safety downgrade.
- `POST /api/v1/rooms/{code}/actions/` — Participant-scoped room gameplay action (`actor_id` enforced server-side).

## 4. WebSocket & Display Authorization Contract
- WebSocket URL `/ws/rooms/{code}/` **rejects** URL query tokens (`?token=` / `?display_token=` closes with `4400`) to prevent credential leaks in URLs/logs.
- Authenticate via `X-Room-Participant-Token` / `X-Room-Display-Token` headers or send an initial `{"type": "authenticate", "token"|"display_token": "..."}` JSON frame immediately after connect.
- TV Display HTTP polling (`/api/v1/rooms/{code}/?display=1`) requires `X-Room-Display-Token` or host authentication (`403` otherwise).

## 3. Standard Error Envelope
All 4xx/5xx API errors return:
```json
{
  "error": {
    "code": "REVISION_CONFLICT | DOMAIN_RULE_ERROR | AUTHENTICATION_FAILED | API_ERROR",
    "message": "Human-readable message",
    "details": {}
  }
}
```
