# After Hours — Security & Privacy

## 1. Application Security
- **Cookies & CSRF:** Session cookie `HttpOnly`, `SameSite=Lax`, `Secure` in HTTPS production; Django CSRF enforcement on state-changing browser endpoints.
- **No Secrets in Client:** Django `SECRET_KEY` and database credentials remain strictly server-side.
- **Injection & XSS Prevention:** Typed placeholder interpolation escapes all player names and user-provided text; strict CSP headers in production Nginx/Next.js config.
- **Authorization & Concurrency:** Every query scopes to `request.user` (or room token); optimistic locking (`state_revision`) and `idempotency_key` protect gameplay state.
- **Rate Limiting:** DRF throttling on auth, room joins, reports, and admin generation endpoints.

## 2. Privacy & Data Minimization
- No mandatory DOB or gender collection.
- Private confessions/inputs (e.g. `Two Truths and a Lie` statements or `Wrong Answers Only` text) live only in transient `RoundState` during the active round and are **not** stored in permanent `History` summaries or analytics logs.
- Users can export (`GET /api/v1/auth/export/`) or permanently delete (`DELETE /api/v1/auth/account/`) their workspace/account data, cascading to profiles, relationships, groups, and sessions.
