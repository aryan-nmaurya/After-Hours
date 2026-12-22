# After Hours — Multiplayer, PWA & Offline Architecture

## 1. Pass-the-Phone (MVP Default)
- Single device acts as host & card surface.
- Private-turn games render an explicit Privacy Handoff Screen (`"Pass the phone to {player}"`) before revealing secret inputs or collecting hidden votes.

## 2. Multi-Device Rooms & TV Display (Subsequent / Channels Ready)
- Expiring 6-character alphanumeric room codes + QR link (`/room/{code}`).
- Scoped `RoomParticipant` bearer tokens isolated per room.
- Django Channels WebSocket group `room_{code}` pushes `snapshot`, `participant_joined/left`, `round_presented`, `vote_progress`, `round_revealed`, `timer_updated`, `session_paused`, `session_completed`.
- TV Display (`/display/{code}`) subscribes to a strictly sanitized public projection with zero private answers or unrevealed votes.
- Timers use server UTC `deadline_at` timestamps; clients render countdowns locally without 1-Hz server writes.

## 3. PWA & Offline Classic Mode
- `frontend/app/manifest.ts` + icons + `public/sw.js` service worker caching static shell & safe versioned classic prompt packs.
- IndexedDB stores offline draft setups, offline exposure history, and signed-out casual settings.
- Offline mode runs the TypeScript parity game engines deterministically for classic pass-the-phone play (no AI calls, no adult/private answer persistence by default).
- Reconnect sync sends idempotent events; server `state_revision` always wins conflicts without silent overwrites.
