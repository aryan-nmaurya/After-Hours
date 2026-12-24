# Performance baseline

Measured 2026-12-24 on commit `028ec44`, before any performance change. No application code, database or `frontend/.next` in the repository was touched.

All times are milliseconds, written as **median / p95**. Where n is 5 or less, p95 is simply the slowest sample.

## Summary

- A production build is fast to move around in: 4-18 ms desktop and 21-89 ms on the throttled phone profile until the new page is on screen.
- `next dev` is many times slower: a first visit to a route compiles it, and even repeat navigation costs 65-120 ms desktop and 0.4-0.9 s throttled.
- In production the slow moments are full page loads (data waits behind `/auth/me`), the full reload from the results screen, and waiting for data on a first visit.
- A next question takes 47-71 ms at the API. Two specific inefficiencies account for much of it.

## Method

### Machine and software

| Item | Value |
|---|---|
| CPU / RAM | Intel i9-14900HX (24 cores, 32 threads), 31.8 GB |
| OS / power | Windows 11 Home 10.0.26300, on AC, Balanced plan |
| Runtimes | Node 24.19.0, Python 3.14.6, Django 5.2.20, DRF 3.18.3, Daphne 4.2.3, Next.js 15.5.31, Playwright Chromium (headless) |

### Setup

- Backend: repository code, `manage.py runserver --noreload` on port 8100, `DEBUG=true`, against a **copy** of `playtest.sqlite3` (31,117 templates, 15,000 approved), local-memory cache.
- Frontend: a **copy** of `frontend/` in a temporary folder, with `NEXT_PUBLIC_API_URL=http://localhost:8100/api/v1`, on port 3100. A dev server on port 3000 was using `frontend/.next` when work started, so nothing was built inside the repository.
- Data: one guest workspace with 6 players, 3 relationships, 3 groups, 20 finished sessions and 1 active session.
- Profiles: `desktop` = 1366x768, no throttling. `mobile4x` = 390x844, touch, CDP CPU throttling 4x. Network is loopback except the `+100 ms` runs.
- Service worker allowed (the app's real behaviour) unless stated.

### Definitions

- **shell**: the new page's heading is in the DOM. **data**: content that depends on the API is in the DOM.
- **cold**: new browser context, empty HTTP cache, existing login cookie. **warm**: reload in the same context.
- **first** transition: first client-side click to that route after loading the source page and letting it go idle. **cached**: second click to the same route, within React Query's 20 s `staleTime`.
- Transition times run from the click to the first frame after the content appears.

### Caveat: a game was running during part of the session

VALORANT was using about 5 CPU cores from roughly 15:07. A repeat of the same production test then ran **2.1-2.3x slower** (desktop `/home` cold data 274 vs 120 ms).

| Clean (before 15:07) | Under load (compare only within the same run) |
|---|---|
| All production tables, API latency, query counts, next-question tables | All `next dev` tables, the service worker A/B test, the SQLite fix check |

The `+100 ms` runs finished around 15:07 and their last routes may be slightly affected. Divide `next dev` figures by about 2 for an idle machine. The conclusion that dev is several times slower than production survives that correction.

## Full page loads

### Production

| Route | Desktop cold FCP | Desktop cold data | Desktop warm data | mobile4x cold FCP | mobile4x cold data | mobile4x warm data |
|---|---|---|---|---|---|---|
| /home | 48 / 60 | 120 / 133 | 85 / 91 | 170 / 224 | 470 / 575 | 267 / 319 |
| /games | 44 / 56 | 104 / 116 | 74 / 84 | 154 / 164 | 420 / 429 | 243 / 254 |
| /setup | 32 / 40 | 83 / 93 | 57 / 65 | 52 / 64 | 346 / 367 | 199 / 210 |
| /players | 36 / 40 | 91 / 139 | 59 / 86 | 126 / 140 | 365 / 405 | 196 / 220 |
| /groups | 32 / 44 | 82 / 98 | 60 / 64 | 108 / 136 | 331 / 398 | 178 / 229 |
| /history | 32 / 44 | 81 / 97 | 58 / 64 | 90 / 108 | 313 / 336 | 170 / 210 |
| /settings | 36 / 48 | 66 / 75 | 41 / 46 | 116 / 136 | 335 / 417 | 181 / 196 |

n = 15 desktop, 12 mobile4x. `/setup` paints a "Loading wizard..." fallback first; its heading arrives at 43 ms desktop and 213 ms mobile4x, against 7-30 ms for other routes.

### Production, mobile4x with 100 ms added latency (n = 5)

| Route | cold FCP | cold data | warm data |
|---|---|---|---|
| /home | 388 / 400 | 784 / 826 | 436 / 450 |
| /games | 368 / 388 | 746 / 868 | 433 / 469 |
| /setup | 280 / 284 | 761 / 781 | 325 / 335 |
| /players | 352 / 356 | 716 / 754 | 387 / 402 |
| /groups | 344 / 360 | 693 / 751 | 382 / 401 |
| /history | 304 / 312 | 693 / 706 | 370 / 385 |
| /settings | 332 / 356 | 564 / 642 | 259 / 264 |

### `next dev`, routes already compiled (under load)

| Route | Desktop cold data | Desktop warm data | mobile4x cold data | mobile4x warm data |
|---|---|---|---|---|
| /home | 819 / 932 | 877 / 3022 | 3077 / 3513 | 2775 / 2887 |
| /games | 897 / 1450 | 822 / 895 | 3324 / 3528 | 2861 / 3155 |
| /setup | 617 / 703 | 641 / 684 | 2512 / 2538 | 2155 / 2826 |
| /players | 635 / 704 | 609 / 675 | 2530 / 2951 | 2175 / 2298 |
| /groups | 597 / 668 | 583 / 670 | 2243 / 2284 | 2019 / 2162 |
| /history | 692 / 819 | 678 / 897 | 2644 / 2838 | 2314 / 2744 |
| /settings | 623 / 682 | 558 / 629 | 2251 / 2303 | 2040 / 2067 |

n = 8 desktop, 4 mobile4x.

## Client-side route transitions

### Production (clean)

Source page is `/home`, except `/home` itself which is entered from `/games`.

| Route | Desktop first shell | Desktop first data | Desktop cached | mobile4x first shell | mobile4x first data | mobile4x cached |
|---|---|---|---|---|---|---|
| /home | 18 / 19 | 57 / 104 | 7 / 9 | 89 / 185 | 150 / 252 | 34 / 43 |
| /games | 14 / 15 | 14 / 15 | 8 / 10 | 87 / 106 | 87 / 106 | 47 / 55 |
| /setup | 12 / 14 | 27 / 48 | 5 / 6 | 52 / 56 | 79 / 104 | 25 / 30 |
| /players | 11 / 14 | 29 / 74 | 7 / 8 | 56 / 82 | 93 / 135 | 31 / 44 |
| /groups | 10 / 11 | 10 / 11 | 5 / 8 | 48 / 55 | 49 / 55 | 22 / 30 |
| /history | 13 / 16 | 13 / 16 | 8 / 10 | 69 / 84 | 69 / 84 | 42 / 49 |
| /settings | 9 / 11 | 20 / 26 | 4 / 6 | 52 / 81 | 67 / 407 | 21 / 25 |

With 100 ms added latency (mobile4x, n = 5), first-visit data rises to 260 / 266 (`/home`), 200 / 205 (`/setup`), 216 / 413 (`/players`) and 197 / 207 (`/settings`). Cached transitions do not change.

### `next dev`, routes already compiled (under load)

| Route | Desktop first data | Desktop cached | mobile4x first data | mobile4x cached |
|---|---|---|---|---|
| /home | 256 / 289 | 76 / 89 | 1566 / 1604 | 710 / 876 |
| /games | 152 / 161 | 99 / 121 | 1035 / 1188 | 717 / 750 |
| /setup | 176 / 207 | 68 / 76 | 826 / 879 | 391 / 439 |
| /players | 174 / 187 | 72 / 81 | 883 / 1000 | 465 / 482 |
| /groups | 111 / 128 | 68 / 87 | 603 / 668 | 429 / 483 |
| /history | 164 / 192 | 120 / 144 | 1233 / 1448 | 920 / 953 |
| /settings | 133 / 159 | 65 / 93 | 685 / 763 | 368 / 429 |

### `next dev`, first visit after starting the server (desktop, under load)

Empty `.next`, service worker blocked, clicked from `/home`.

| Step | webpack, the default (n = 5) | `--turbopack` (n = 4) |
|---|---|---|
| First load of /home | 8178 / 9137 | 4509 / 4674 |
| Click to /games | 993 / 1051 | 675 / 726 |
| Click to /players | 671 / 741 | 666 / 704 |
| Click to /history | 636 / 699 | 676 / 696 |
| Click to /groups | 554 / 651 | 559 / 591 |
| Click to /settings | 1185 / 1325 | 632 / 648 |
| Click to /setup | 809 / 928 | 660 / 697 |
| Click back to /home (compiled) | 109 / 130 | 262 / 294 |

## Network requests

Production, desktop, cold load and then client transitions.

| Route | Requests | API | Scripts | RSC prefetch | Depth | Cold KB | JS KB | Warm KB | First click calls | Cached click |
|---|---|---|---|---|---|---|---|---|---|---|
| /home | 39 | 4 | 22 | 9 | 7 | 387 | 236 | 43 | groups, history (+2 RSC, 3 JS) | 0 |
| /games | 32 | 2 | 19 | 7 | 6 | 294 | 182 | 6 | none | 0 |
| /setup | 35 | 5 | 19 | 7 | 8 | 245 | 145 | 16 | players, relationships | 0 |
| /players | 33 | 3 | 19 | 7 | 6 | 290 | 182 | 5 | players, relationships | 0 |
| /groups | 33 | 3 | 19 | 7 | 6 | 293 | 182 | 9 | players | 0 |
| /history | 33 | 2 | 19 | 8 | 7 | 315 | 182 | 31 | none | 0 |
| /settings | 32 | 2 | 19 | 7 | 7 | 286 | 182 | 1 | auth/me | 0 |

- **Depth** is the longest run of requests where each starts after the previous one ended, prefetches included. The chain that data depends on is four deep: document, JS, `/api/v1/auth/me/`, then the data calls.
- **Duplicates:** only `/settings`, which calls `/auth/me/` twice. No request errors or 429s were recorded.
- `next dev` sends 2.2-2.4 MB per cold load (about 2.2 MB of it JavaScript), roughly ten times production.
- A new browser also makes the service worker fetch `/`, `/home`, `/games`, `/players`, `/history` and `/offline` (seen in the dev server log).

## JavaScript per route (production build)

| Route | Page chunk | First Load JS |
|---|---|---|
| shared by all | - | 103 kB |
| /home | 5.1 kB | 129 kB |
| /games | 3.54 kB | 127 kB |
| /setup | 10.4 kB | 136 kB |
| /players | 5.1 kB | 124 kB |
| /groups | 3.68 kB | 122 kB |
| /history | 3.63 kB | 122 kB |
| /settings | 4.34 kB | 123 kB |
| /admin | 9.26 kB | 128 kB |
| /room/[code] | 3.68 kB | 157 kB |
| /offline | 2.34 kB | 168 kB |
| /play/[sessionId] | 9.99 kB | 174 kB |

Bundle size is not a significant cause of slow navigation. The animation library (41 kB gzipped) is already confined to play, room and offline.

## API latency and database queries

HTTP latency: 40 requests after 3 warm-ups, real server. Queries: Django test client with `CaptureQueriesContext` on a second database copy, median of 10.

| Endpoint | HTTP | Queries | SQL time | In-process time | Response |
|---|---|---|---|---|---|
| GET /auth/me/ | 15.5 / 17.9 | 2 | 0.2 | 1.3 | 209 B |
| GET /games/ | 30.8 / 33.6 | 3 | 12.0 | 14.4 | 5.4 KB |
| GET /groups/ (3 groups) | 15.6 / 19.6 | 8 | 0.8 | 5.7 | 5.7 KB |
| GET /history/ (21 sessions) | 18.4 / 29.7 | 5 | 0.7 | 7.7 | 30 KB |
| GET /players/ | 15.6 / 17.2 | 3 | 0.3 | 2.0 | 2.5 KB |
| GET /relationships/ | 15.7 / 16.8 | 3 | 0.3 | 1.6 | 1.1 KB |
| GET /sessions/{id}/ | 15.4 / 19.0 | 6 | 0.6 | 4.0 | 3.3 KB |
| OPTIONS preflight | 15.6 / 16.4 | - | - | - | - |

Many HTTP medians sit near 15.5 ms, which matches the Windows timer interval (15.6 ms). Use the in-process column to compare server cost.

Scaling:

| Case | Queries | SQL time | In-process time | Response | HTTP |
|---|---|---|---|---|---|
| /groups/, 1 group | 6 | 0.6 | 3.5 | 1.9 KB | - |
| /groups/, 10 groups | 15 | 1.6 | 12.5 | 19 KB | - |
| /history/, 0 sessions | 3 | 0.3 | 1.5 | 2 B | - |
| /history/, 50 sessions | 5 | 1.0 | 15.7 | 73 KB | 30.2 / 36.7 (51 sessions) |

## Next-question latency

### Session API, real HTTP (30 per game)

| Game | Start session | Next question |
|---|---|---|
| truth_or_dare | 65 | 70.6 / 78.0 (plus `choose_kind` 58.6 / 73.0) |
| never_have_i_ever | 60 | 55.6 / 65.9 |
| most_likely_to | 55 | 60.8 / 69.5 |
| would_you_rather | 53 | 47.9 / 60.0 |
| rapid_fire (next item) | 61 | 46.9 / 61.4 |
| hot_seat (next item) | 49 | 47.0 / 52.3 |
| mixed, 4 games, random | 67 | 53.0 / 67.4 |

### In-process, per "next question"

| Case | Queries | SQL time | In-process time |
|---|---|---|---|
| never_have_i_ever | 39 | 11.6 | 36.1 |
| most_likely_to | 39 | 11.8 | 38.1 |
| truth_or_dare (round change) | 43 | 20.5 | 49.6 |
| truth_or_dare `choose_kind` (1 sample) | 36 | 13.1 | 39.2 |
| mixed, 4 games | 41 | 12.0 | 38.4 |
| candidate pool cache cold | 40 | 12.7 | 37.5 |

### In the browser (production, click "Skip" until the new round is painted, n = 30)

| Profile | Next question | Play page warm load (n = 8) |
|---|---|---|
| desktop | 66.6 / 77.9 | 50 / 64 |
| mobile4x | 75.3 / 89.2 | 135 / 174 |

A cProfile run shows question retrieval (`select_next_prompt`) is about 27-44 ms of each request.

## Proven causes of slow navigation, by impact

### 1. The app is run with `next dev`

- Where: `frontend/package.json:6`, `README.md:31`. Both dev servers were running when work started.
- Evidence: first load 8.2 s and first visits 0.55-1.2 s after a server start; cached transitions 65-120 ms desktop and 0.4-0.9 s mobile4x against 4-9 ms and 21-47 ms in production; 2.2 MB of JavaScript per load.
- Fix: play and judge speed from `npm run build` then `npm start`. For development, try `next dev --turbopack` (first load of `/home` about halved; repeat clicks were slower in this run, so measure again on an idle machine). `next start` warns about `output: "standalone"`; serve `.next/standalone/server.js` for real deployments.

### 2. Data on a full load waits behind `/auth/me`

- Where: `frontend/lib/api.ts:56-59` (every call awaits `ensureWorkspaceReady`, lines 35-50) and `frontend/components/providers/AppProviders.tsx:29`. Every page is a client component, so the static HTML holds no data.
- Evidence: the chain is document, JS, `/auth/me`, data. mobile4x cold data is 313-470 ms although first paint is 52-170 ms. With 100 ms latency it is 564-784 ms, and the gate is one whole round trip of that.
- Fix: do not block reads when a session already exists (only mutations need the CSRF cookie; on 401/403, bootstrap and retry). Keep the last query results in IndexedDB and show them while refreshing.

### 3. The results screen reloads the whole app

- Where: `frontend/components/games/GameplayStage.tsx:178-183` and `frontend/app/play/[sessionId]/page.tsx:149` use `<a href="/home">`.
- Evidence: "Back Home" takes 97 / 131 ms desktop and 223 / 296 ms mobile4x to show `/home` data (n = 8), against 7 and 34 ms for a cached client transition. It also discards the React Query cache.
- Fix: use `next/link`, and invalidate the `history` query when a session finishes.

### 4. A first visit shows empty content until the API answers

- Where: queries start only when the page mounts: `frontend/app/setup/page.tsx:72-91`, `players/page.tsx:40-48`, `groups/page.tsx:16-24`, `home/page.tsx:39-52`, `settings/page.tsx:22-25`. Lists default to `[]`, so loading looks the same as having none.
- Evidence: data lags the shell by 11-39 ms desktop and 15-61 ms mobile4x, and by 135-172 ms with 100 ms latency.
- Fix: `prefetchQuery` for the destination's keys on touch/hover or when idle; show skeletons while loading.

### 5. No feedback between a tap and the new page

- Where: there is no `loading.tsx` anywhere, and each page renders its own `<AppShell>` (for example `home/page.tsx:57`), so the shell is remounted and the active tab changes only after the new page commits.
- Evidence: in dev on mobile4x the screen is unchanged for 0.6-1.2 s after a first click. In production the delay is under 100 ms, and remounting the shell is not a measurable cost on its own.
- Fix: move the shell to a shared route-group layout, add `loading.tsx`, and show a pending state on the tapped link (`useLinkStatus`).

### 6. The service worker goes to the network first for everything

- Where: `frontend/public/sw.js:18-36`; precache of six pages at `sw.js:2-8`; registered in dev too (`AppProviders.tsx:32`).
- Evidence: interleaved A/B on `/home`, mobile4x, 12 per arm, under load: warm reload 722 ms with the worker, 595 ms without (+21%). Cold loads were equal (1302 vs 1301 ms).
- Fix: cache-first for `/_next/static/`, network-first only for documents, and do not register in development.

## Slow gameplay and server causes

### A. The card lookup uses the wrong SQLite index

- Where: `backend/apps/content/retrieval.py:601-607`.
- Evidence: `id IN (...) AND review_status='approved'` is planned on the `review_status` index (15,000 rows) instead of the primary key: 8.5-9 ms per execution inside a request, one or two per draw. In the sqlite3 module on 60 ids: 10.0 ms as written, 0.37 ms forced onto the primary key. The database has no `ANALYZE` statistics; after `ANALYZE` on a copy the plan switched to the primary key (26.4 to 0.9 ms, under load).
- Fix: run `ANALYZE` (or `PRAGMA optimize`) after migrations and content loads on SQLite. This does not apply to PostgreSQL, which was not tested.

### B. Truth or Dare draws a card it throws away

- Where: `backend/apps/game_sessions/services.py:262-263` draws a truth card at round creation, `:193` records it as seen, and `:295` and `:298` then discard it. `choose_kind` draws again.
- Evidence: 21 rounds dealt, 21 exposure rows before any choice was made, 22 after one choice. A round change costs 20.5 ms of SQL against 11.6 ms for other games.
- Fix: do not bind a prompt when creating a `truth_or_dare` round. This also stops one card being used up per round.

### C. About 40 queries per next question

- Where: players and session are reloaded repeatedly (`services.py:37-45`, `:142-151`, `:250`, `:557`; `retrieval.py:198-216`, `:513-517`; `game_sessions/serializers.py:86-88`), while `game_sessions/views.py:36` prefetches all rounds that the serializer then does not use.
- Evidence: 39-43 queries with 6-10 repeated statements.
- Fix: load players once per request and pass them down. Fix A and B first: they are larger.

### D. `/games/` recounts the whole library on every call

- Where: `backend/apps/games/views.py:13-19`, used by `/home`, `/games` and `/setup`.
- Evidence: 12 ms of its 14.4 ms is SQL; it is the slowest read endpoint.
- Fix: cache the counts and clear them when content is reviewed. A covering index also works (29.6 to 7.5 ms on a copy, under load), but the column order tried pulled the card lookup in A onto it (0.9 to 4.3 ms).

### E. Smaller

- `/groups/` makes one query per group: `backend/apps/groups/serializers.py:33-35` bypasses the prefetch. Use `Prefetch` with ordering.
- `/history/` returns up to 50 sessions with a `rounds` list that neither web page declares or reads: `backend/apps/history/views.py:12-41`. Check the mobile app before removing it.

## Re-render hot spots

Found by reading the code. No profiler was run, and none of these showed up as a navigation cost.

- `components/games/GameplayStage.tsx:79-127`: the countdown re-renders the whole 1,224-line component every second.
- `app/setup/page.tsx`: one component holds all wizard state, so every keystroke re-renders it all.
- `app/setup/page.tsx:72-128`: `= []` defaults are new arrays on each render while loading, so the draft effect (which depends on `groups`) re-runs and re-reads IndexedDB until the query returns.
- `app/players/page.tsx:27-48`: form state lives at page level, so typing re-renders both lists.
- `app/setup/page.tsx:90`, `app/home/page.tsx:40`, `app/games/page.tsx:16`: `listOfflineGameDefinitions()` is rebuilt on every render.

## Noticed while measuring (not speed)

- `hot_seat` with moods funny + icebreaker ran out of cards in 12 of 30 draws: that room had 40 eligible funny cards and no icebreaker cards.
- `app/settings/page.tsx:109` shows "Account Connected" to a guest until `/auth/me` returns.
- From code, not tested: on a browser's very first visit to `/settings`, the two `/auth/me` calls could each create a guest account.

## Reproducing

Scripts and raw JSON are in `C:\Users\aryan\AppData\Local\Temp\claude\s\108380571306\scratchpad\perf\` (temporary; copy them elsewhere to keep them): `seed.cjs`, `api.cjs`, `queries.py`, `browser.cjs`, `play.cjs`, `devfirst.cjs`, `swab.cjs`, `fixcheck.py`, `gen.py`.
