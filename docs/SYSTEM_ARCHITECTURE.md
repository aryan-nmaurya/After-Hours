# After Hours — System Architecture

## 1. Architectural Style
Modular monolith split into a **Next.js (App Router, TypeScript)** frontend/PWA and a **Django 5 / Django REST Framework** backend with PostgreSQL, Redis, Celery, and Django Channels.

```text
+-------------------------------------------------------------------+
|                        Client / Browser / PWA                     |
|  Next.js App Router + Tailwind v4 + Motion + Zustand + TanStack   |
|  Offline Classic Engine (TS parity) + IndexedDB Drafts/Pack Cache |
+---------------------------+-------------------+-------------------+
                            | REST /api/v1      | WebSocket /ws/rooms
                            v                   v
+-------------------------------------------------------------------+
|                   Django + DRF + Channels Backend                 |
|  apps/accounts      apps/players       apps/relationships         |
|  apps/groups        apps/content       apps/games                 |
|  apps/sessions      apps/multiplayer   apps/intelligence          |
|  apps/history       apps/moderation    apps/analytics             |
+---------------+-----------------------------------+---------------+
                |                                   |
                v                                   v
      +-------------------+               +-------------------+
      |   PostgreSQL 16   |               |   Redis + Celery  |
      | Authoritative DB  |               | Cache, Presence,  |
      |                   |               | Batch Generation  |
      +-------------------+               +---------+---------+
                                                    |
                                                    v
                                          +-------------------+
                                          | Google AI Studio  |
                                          |   Gemini API      |
                                          +-------------------+
```

## 2. Repository Structure
- `frontend/`: Next.js App Router (`home`, `games`, `players`, `groups`, `history`, `settings`, `setup`, `play`, `room`, `display`, `admin`), shared design system, game renderers, offline parity engines, Vitest & Playwright tests.
- `backend/`: Django project (`afterhours/`) + modular apps (`accounts`, `players`, `relationships`, `groups`, `content`, `games`, `sessions`, `multiplayer`, `intelligence`, `history`, `moderation`, `analytics`).
- `content/`: JSON schemas, pilot seed fixtures, generation manifests, review exports.
- `docs/`: Specifications, game rules (`docs/games/*.md`), testing & deployment guides.
- `infra/`: Docker Compose, Nginx reverse proxy config, CI workflows.

## 3. Data & Auth Flow
- Every browser receives a secure HttpOnly workspace cookie (`ah_session` + CSRF token) on first interaction so guest sessions, profiles, and saved groups work seamlessly without forced registration.
- Authenticated users (`UserAccount`) persist across devices and can adopt an existing guest workspace.
- All session mutations use monotonic `state_revision` optimistic locking and idempotency keys (`X-Idempotency-Key` / `idempotency_key` payload).
