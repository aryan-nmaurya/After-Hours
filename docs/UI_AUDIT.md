# Frontend audit before the UI/UX redesign

Audit for [RELEASE_PLAN.md](RELEASE_PLAN.md) section 1 and 3. Date: 2026-12-24, at commit `028ec44`.

**How it was done.** Reading `frontend/` and the matching backend code. The app was **not** run, so nothing here is
visually verified and there are no screenshots. Two things were executed: a CORS preflight through Django's test
client, and a contrast calculation from colour values. Defects marked *(by reading)* were not reproduced.

Paths are relative to `frontend/` unless they start with `backend/`. `Stage` means
`components/games/GameplayStage.tsx`.

## 0. Defects to fix as part of the redesign

A redesign that only restyles would carry these over.

| # | Severity | Defect | Where |
|---|---|---|---|
| 1 | Critical | Would You Rather has **no Reveal button**. `reveal` is allowed, so the percentage panel can never appear. | `Stage:617-650` |
| 2 | Critical | Pass-the-phone Never Have I Ever and Would You Rather have **no voter selector**. Every tap is recorded as the same actor (`players[0]`), so each tap overwrites and totals never exceed 1. | `Stage:97-98, 628-633, 661` |
| 3 | Critical | "Delete Workspace & Offline Data" runs on **one tap with no confirmation**. | `app/settings/page.tsx:168` |
| 4 | High | Multi-device joiners cannot act or poll cross-origin: CORS does not allow `X-Room-Participant-Token` (verified: preflight allows only the django-cors-headers defaults). Dev is cross-origin (:3000 to :8000). Errors are not shown during play. | `backend/afterhours/settings.py:151-156`, `app/room/[code]/page.tsx:42, 79-95` |
| 5 | High | The TV display asks for a "Host Display Token" that **no screen ever shows**. The API returns it; the UI keeps only `code`. TV works only in the host's own browser session. | `app/play/[sessionId]/page.tsx:96-103, 160-180`, `app/display/[code]/page.tsx:39-48` |
| 6 | High | The host's `/play` screen has no socket or polling. Actions by room members do not appear, and the host's next action gets a 409 that is swallowed. | `app/play/[sessionId]/page.tsx:17-43` |
| 7 | High | No gameplay mutation shows errors (409, "session not active", no cards left, network). Game buttons except ToD, WYR, ToT, skip, decline and Next ignore `isBusy`. | `app/play/[sessionId]/page.tsx:22-135`, `Stage:654-1141` |
| 8 | High | "Replay Last Crew" does not replay: it links to `/setup?replay=<id>` and setup reads only `game` and `group`. | `app/home/page.tsx:138`, `app/setup/page.tsx:47-48` |
| 9 | Medium | User text is escaped twice. The engines HTML-escape, then React escapes, so apostrophes show as `&#x27;` in Wrong Answers Only, Two Truths and Friendship Test. | `backend/apps/games/engines/core_games.py:440, 516, 591`, `features/games/engines/base.ts:51` |
| 10 | Medium | Many API errors show as "Request failed (404)": views that return `{"detail"}` directly bypass the `{error:{...}}` wrapper that `apiFetch` reads. Example: wrong room code. | `backend/apps/multiplayer/views.py:72`, `lib/api.ts:88-95` |
| 11 | Medium *(by reading)* | A saved Adult/Teen draft is likely clamped to Normal on reload: the draft hydrates before `/players/` returns, so the cap is computed for zero players. It errs on the safe side. | `app/setup/page.tsx:96-128, 159-180` |
| 12 | Medium | The setup draft restores only players, guests, maturity and games. Rotation, round limit and device mode are saved but not restored; mood and intensity are not saved. | `app/setup/page.tsx:115-141` |
| 13 | Medium | After deleting the workspace, `bootstrapped` stays true, so no new guest is created until a full reload. | `lib/api.ts:33-52`, `app/settings/page.tsx:41-50` |
| 14 | Medium | On a room participant's phone, `onPause` is absent but `onFinish` is a no-op, so the End button does nothing. Skip is open to everyone. | `app/room/[code]/page.tsx:125-132` |
| 15 | Medium *(by reading)* | In a room, any participant can tap through the handoff curtain and submit the active player's statements or secret answer; the engines do not check the actor for those two actions. A joiner whose name matches no session player is recorded with a participant id in a `SessionPlayer` foreign key, which is likely to fail. | `Stage:512-528`, `core_games.py:511-595`, `backend/apps/multiplayer/views.py:155-165` |
| 16 | Low | Theme is not persisted; reload returns to dark. | `stores/useAppStore.ts:11-27` |
| 17 | Low | Timers are client-only and ignore `deadline_at`; reload or resume restarts them in full. Nothing happens at zero. | `Stage:108-127` |
| 18 | Low | `rendered_payload.secondary_text`, `target_player_id`, `surprise_event`, `pool_exhausted` are never rendered. An exhausted pool looks like a normal card, and in Truth or Dare "Next Round" still awards a point. | `Stage:229-253`, `backend/apps/game_sessions/services.py:185-191` |

**Missing screens:** there is no sign-in, sign-out, player edit, relationship delete, or group edit UI. An existing
account cannot log in from the app (`/settings` only registers), so `/admin` cannot be reached by a reviewer
through the UI. On mobile no link leads to `/admin`, and `/setup` and `/offline` are linked only from page content.

## 1. Routes and states

All pages are client components except `app/layout.tsx` and `app/page.tsx`. There are no route handlers,
middleware, server actions, `next/image`, `error.tsx`, `loading.tsx` or `not-found.tsx`.

| Route | Shell | Queries | States |
|---|---|---|---|
| `/` | none | none | Server `redirect("/home")`. |
| `/home` | yes | games, groups, history | Hero; card 1: Resume (ACTIVE/PAUSED) or Player Roster; card 2: Replay (a COMPLETED exists) or Saved Groups; card 3: join by code; up to 3 quick-launch groups (hidden if none); 12 game cards (offline definitions as placeholder). No loading or error UI. |
| `/games` | yes | games | 12 cards with approved counts per age bucket once the API answers. No loading or error UI. |
| `/setup` (`?game=`, `?group=`) | yes | players, relationships, groups, games | Suspense fallback; 6 steps (Players, Relationships, Safety & Vibe, Games, Rotation & Mode, Review); sticky-looking Back/Next (not actually sticky); launching; `launchError`. |
| `/play/[sessionId]` | no | session | Loading; "Could not load session" + Return Home; room QR overlay; then Stage states below. |
| Stage | | | COMPLETED (leaderboard, Play Again, Back Home); PAUSED (Resume, End Session); no round = blank; handoff curtain; per-game by `round.status`; mood drawer; report row. |
| `/offline` | setup only | none | Form (names, game, min-player alert); then Stage with `isOffline`. |
| `/players` | yes | players, relationships | Add form; pair form; roster (empty state); pair list (hidden if empty). No mutation errors shown. |
| `/groups` | yes | players, groups | Create form; group cards. No empty state, no errors. |
| `/history` | yes | history | Loading; empty + CTA; cards with status, rounds, maturity, scores, Resume/Replay. |
| `/settings` | yes | me | Theme; register form or "Signed in as"; export; delete; `statusMsg`. |
| `/room/[code]` | no | manual | Join form (+error); Stage, updated by WebSocket and 5 s polling. |
| `/display/[code]` | no | manual, 2.5 s | Token form; "Waiting for room"; TV card with prompt and scores. No reveal, options, timer or results view. |
| `/admin` | yes | coverage, then metrics and quality | Loading is blank; permission banner; dashboard + `DraftReviewStudio`. |
| `/manifest.webmanifest` | | | Generated from `app/manifest.ts`; SVG icons only. |

## 2. Components and modules

| File | Role |
|---|---|
| `components/layout/AppShell.tsx` | Desktop sidebar (8 links incl. Content Studio, theme toggle); mobile top bar (Groups, Settings) and 4-tab bottom bar (Home, Games, Players, History). |
| `components/providers/AppProviders.tsx` | TanStack Query (`staleTime` 20 s, `retry` 1), `MotionConfig reducedMotion="user"`, workspace bootstrap, service worker registration, theme attribute. |
| `components/games/GameplayStage.tsx` | One 1,224-line component for all 12 games, all states. Props: `session`, `onAction(type, payload, actorId)`, `onSkip`, `onDecline?`, `onPause?`, `onResume?`, `onFinish`, `onReplay?`, `onReport?`, `onOpenRoom?`, `onUpdateMoods?`, `onPlaytestRate?`, `isBusy?`, `isOffline?`. An absent callback hides its control. |
| `components/games/GameArtwork.tsx` | `GameEmblem` (sizes sm/md/lg) and `getGameArt`: per-game gradient, accent, badge text, lucide icon. |
| `components/admin/DraftReviewStudio.tsx` | Filters, batch review, rewrite, history, draft playtest dialog. |
| `app/setup/page.tsx` | `SetupWizardInner` holds the whole wizard in one component. |
| `features/games/registry.ts`, `engines/*` | 12 offline TypeScript engines and their definitions. |
| `features/games/pilotPack.ts` | `MOOD_CATALOGUE` (13 moods, used online too), offline prompts, `pickOfflinePrompt`. |
| `lib/api.ts` | `apiFetch`, `ApiError`, guest bootstrap, CSRF header, room token header. |
| `lib/offline-db.ts` | IndexedDB `afterhours_offline_v1` / `drafts`; only key `setup_wizard_draft`. |
| `lib/types.ts` | API types. `GameDefinition` omits `is_group_round`. |
| `stores/useAppStore.ts` | Theme only. |
| `app/globals.css` | CSS variables for dark/light, reduced-motion override. Components mostly use raw Tailwind colours, not the tokens. |

There are **no shared Button, Card, Input, Select, Dialog, Toast, Avatar or PlayerChip primitives**. Build them first.

## 3. Workflows and tap counts

Counted from the code. A tap includes focusing a field; typing is not counted. `<select>` counts as 2 (open, pick).

| Workflow | Path | Taps |
|---|---|---|
| New game from zero, 2 named profiles, default Truth or Dare | Start New Game; (name field, Add Player) x2; Next x5; Start Session | **11** (+1 TRUTH/DARE for the first card) |
| Same with 2 guests | (guest field, Add Guest) x2 | 11 |
| Same, 2 verified adults in Adult mode | +age field and checkbox per player, +Adult card | 16 |
| Returning, draft restored or saved group | Start New Game (or group tile); Next x5; Start | **7** |
| Pick a game from Home/Library | game card; Next x5; Start | 7 (with draft) |
| Resume | Home resume card | 1 (2 if paused: +Resume) |
| Resume from History | History tab, Resume | 2 (3 if paused) |
| Replay | result screen Play Again: 1; History tab + Replay Crew: 2; Home "Replay Last Crew": 7 and it does not replay | |
| Join a room | code field, Join, name field, Join Party | 4 (QR scan: 2) |
| Host opens room | QR icon, Close | 2 |
| Offline | Offline Classic, Start Offline Game | 2 (+2 to change game) |
| Change mood mid-game | Vibe, mode, mood(s), Apply | 3 or more |

Per round, pass-the-phone, `n` players:

| Game | Taps | Note |
|---|---|---|
| Truth or Dare | 2 | choose, Next Round |
| Never Have I Ever | 1 (verbal) or choices + Reveal + Next | totals broken (defect 2) |
| Most Likely To | full secret vote `3n` (n=3: 9) | first voter `1`, later voters `3`, + Reveal + Next |
| Would You Rather | 2 | no reveal (defect 1) |
| This or That | 1 | auto-advances; choice never shown |
| Rapid Fire | `k + 3` | Start, k answer/pass, Finish Burst, Next |
| 5 Second Rule | 3 | Start, judge, Next |
| Hot Seat | 3 | auto-advances after third |
| Wrong Answers Only | about `4n` | voter select, field, Submit per player; Reveal; Pick (auto-advances) |
| Finish the Sentence | 1 | typing optional |
| Two Truths and a Lie | n=2: about 9 | unlock, 3 fields, lie radio, Lock, guess, Reveal, Next |
| Friendship Test | n=2: 6 | unlock, answer, Lock, guess, Reveal, Next |

Shortening setup: a one-screen "players, then Play" path with safe defaults would cut 11 to about 6. Relationships,
vibe, rotation and review can be optional. The safety cap must still be computed and shown.

## 4. API calls (a redesign must keep sending these)

Base: `NEXT_PUBLIC_API_URL`, else `<protocol>//<hostname>:8000/api/v1` (`lib/api.ts:1-9`). All requests use
`credentials: "include"`; non-GET adds `X-CSRFToken` from the `csrftoken` cookie. Keep trailing slashes.
Before the first call, `GET /auth/me/` creates the guest workspace (`lib/api.ts:35-52`); it is a one-request waterfall.
Errors expected as `{error:{code,message,details}}`.

| Screen | Call | Request body | Response fields used |
|---|---|---|---|
| all | `GET /auth/me/` | | `id, username, email, display_name, is_guest_account, is_reviewer` |
| home, games, setup | `GET /games/` | | `slug, name, tagline, description, min_players, max_players, supports_*, is_group_round, accent_color, approved_counts{normal,teen,adult}` |
| setup, players, groups | `GET /players/` | | `id, display_name, age, age_band, adult_verified, comfort_boundaries, ...` |
| players | `POST /players/` | `{display_name, age\|null, adult_verified, comfort_boundaries:{max_intensity, allow_physical_contact, excluded_topics[]}}` | |
| setup | `POST /players/` | `{display_name, age\|null, adult_verified}` | `id` |
| players | `PATCH /players/{id}/` | `{is_archived:true}` | |
| setup, players | `GET /relationships/` | | `id, player_a, player_b, label_a_to_b, confirmation_state` |
| setup, players | `POST /relationships/bulk/` | `{relationships:[{player_a, player_b, label_a_to_b, confirmation_state}]}` | |
| home, setup, groups, admin | `GET /groups/` | | `id, name, players[], default_config` |
| groups, setup | `POST /groups/` | `{name, player_ids[], default_config:{maturity_mode}}` | |
| groups | `DELETE /groups/{id}/` | | 204 |
| setup | `POST /sessions/` | `{player_ids[], guest_names[], maturity_mode, selected_games[], rotation_mode, round_limit\|null, device_mode, mood_mode, selected_moods[], moods[], max_intensity}` | `id` |
| setup, replay | `POST /sessions/{id}/start/` | none | snapshot |
| play | `GET /sessions/{id}/` | | snapshot |
| play | `POST /sessions/{id}/actions/` | `{action_type, actor_id\|null, payload, expected_revision, idempotency_key}` | snapshot |
| play | `POST /sessions/{id}/skip/`, `/decline/` | `{expected_revision, idempotency_key}` | snapshot |
| play | `POST /sessions/{id}/pause/`, `/resume/`, `/finish/` | none | snapshot |
| play, history | `POST /sessions/{id}/replay/` | none | draft snapshot `id`, then start |
| play | `POST /sessions/{id}/moods/` | `{mood_mode, selected_moods[]}` | snapshot |
| play | `POST /reports/` | `{session, template\|null, reason}` | ignored |
| play, admin | `POST /playtesting/feedback/` | `{template_id, entertainment_answers:{entertaining, ...}}` | ignored |
| play | `POST /rooms/` | `{session_id}` | `code` (also returns `participant_token, display_token, expires_at`) |
| room | `POST /rooms/join/` | `{code, display_name}` | `participant_token, session_player_id, session` |
| room | `GET /rooms/{code}/` + `X-Room-Participant-Token` | | `session` (also `participants[]`, unused) |
| room | `POST /rooms/{code}/actions/` + token | same as session actions | snapshot |
| room | `WS /ws/rooms/{code}/` | first frame `{type:"authenticate", token}`; never put a token in the URL | `{type, payload:{session}}` |
| display | `GET /rooms/{code}/?display=1` + `X-Room-Display-Token` | | `session` |
| history, home | `GET /history/` | | `id, status, maturity_mode, current_round_number, selected_games, players[{id,display_name,score}], updated_at` |
| settings | `POST /auth/register/`, `GET /auth/export/`, `DELETE /auth/account/` | register: `{email, password, display_name?}` | |
| admin | `GET /admin/coverage-matrix/`, `/retrieval-metrics/`, `/quality-overview/`, `/templates/?status&game_id&primary_mood&maturity_bucket&intensity&q&limit`, `/templates/{id}/history/`, `/templates/playtest/?group_id&...&limit=30` | | see `app/admin/page.tsx`, `DraftReviewStudio.tsx:18-65` |
| admin | `POST /admin/templates/{id}/review/`, `/templates/batch-review/` | `{decision, notes, en?}`; `{template_ids[], decision, notes}` | `updated_count` |

**Snapshot** (`lib/types.ts:124-149`): `id, status, device_mode, maturity_mode, locale, rotation_mode, mood_mode,
selected_moods, round_limit, current_round_number, current_game_slug, state_revision, configuration,
players[{id, display_name, score, seat_order, ...}], current_round{id, round_number, game_slug, status,
active_player_id, target_player_id, rendered_payload, public_state, allowed_actions, deadline_at}, results`.
`rendered_payload`: `template_id, prompt_kind, prompt_text, secondary_text, options[], timer_hint_seconds,
coordination_mode, cvc_meta, maturity_bucket, targeting_type, physical_contact_type, optional_contact_notice,
relationship_badge, selected_mood, mood_label, is_surprise_round, surprise_event` or `fallback, pool_exhausted`.

Setup launch is up to 5 sequential requests (relationships, refetch, group, session, start). A group-save failure
is silently ignored (`app/setup/page.tsx:264`).

## 5. The 12 games

Common to every round: header (emblem, round n/limit, maturity, Vibe, QR, Pause, End), chips (turn or "Group
Round", relationship, mood, Surprise Twist), thumbs-up, report, prompt headline
(`cvc_meta.instructions || prompt_text`), coordination chip, couple-vs-couple banner with scoring and tie-breaker,
contact notice, and footer "Skip (No Penalty)", "Decline Challenge", and "Next Round" (only if `complete` is in
`allowed_actions`). `skip` is allowed in every live state. All 12 share one card layout; only the block below the
prompt differs (`Stage:531-1151`).

Source of truth: `backend/apps/games/engines/core_games.py`, mirrored in `features/games/engines/coreGames.ts`.

| Game (min) | States: allowed actions (besides skip) | Current UI | Distinct interaction to design for | Score |
|---|---|---|---|---|
| `truth_or_dare` (2) | SELECTING: `choose_kind{kind}`; PRESENTED: `complete` | two big TRUTH/DARE buttons, then prompt | fork in the road: card flip per path | active +1 |
| `never_have_i_ever` (2, group) | PRESENTED/COLLECTING: `submit_response{choice: have\|never\|pass}`, `reveal`, `complete`; REVEAL: `complete` | 3 chips + Reveal; 3 count tiles | private tap per person, anonymous totals only | none |
| `most_likely_to` (3, group) | same shape with `submit_vote{target_player_id}` | voter select + "Nominate X" buttons; winner box (`tally` unused) | pass-and-vote with avatars, podium reveal | each winner +1 |
| `would_you_rather` (2, group) | same shape with `cast_choice{option: A\|B}` | two option cards; percentages (unreachable) | split screen, room divides | none |
| `this_or_that` (2) | PRESENTED: `pick_option{option}`, `complete` | same two cards | swipe or snap tap, instant next | none |
| `rapid_fire` (2) | PRESENTED: `start_timer`; COLLECTING: `answer_item`, `pass_item`, `finish_burst`; REVEAL: `complete` | text countdown, 3 buttons; new prompt per item | full-screen clock, two huge zones, streak counter (`items_answered`, `items_passed`, `timer_seconds`) | active +1 per answer |
| `five_second_rule` (2) | PRESENTED: `start_timer`, `judge{outcome: success\|failed}`; COLLECTING: `judge`; REVEAL: `complete` | text countdown; judge buttons; `outcome` not shown | shrinking ring, group verdict | success +1 |
| `hot_seat` (2) | PRESENTED: `answer_prompt`, `skip_prompt`, `finish_seat` | "Question i of 3", 3 buttons | spotlight with 3-dot progress (`seat_index`, `seat_prompts_total`, `answered_count`) | active +1 per answer |
| `wrong_answers_only` (2, group) | PRESENTED/COLLECTING: `submit_answer{text<=240}`, `reveal`, `complete`; REVEAL: `pick_winner{winner_id}`, `complete` | player select + input; answer list with "Pick X" | anonymous answer cards, crown the winner | picked +1 |
| `finish_the_sentence` (2) | `complete{text?}` | optional input | typewriter line, speak or type (`completion_preview` never shown) | none |
| `two_truths_and_a_lie` (2) | SELECTING: `submit_statements{statements[3]<=200, lie_index 0-2}`; COLLECTING: `submit_guess{guess_index}`, `reveal`; REVEAL: `complete` | handoff curtain; 3 inputs + radios; guesser select; lie box | secret writing, then three cards, flip the lie | correct guessers +1; teller +1 if under half correct |
| `friendship_test` (2) | SELECTING: `submit_secret_answer{answer<=160}`; COLLECTING: `submit_guess{guess}`, `reveal`; REVEAL: `complete` | curtain; option chips or input (visible text); guess; answer box (`matched_player_ids` unused) | lock-and-guess, match celebration | each exact match +1 |

`round.status` values: SELECTING, PRESENTED, COLLECTING, REVEAL, COMPLETED, SKIPPED. Drive buttons from
`allowed_actions`, and add Reveal wherever `reveal` is allowed. A finished round immediately returns the next one,
so transitions must animate between snapshots without delaying input. Scores are visible during play only on
desktop (`Stage:1159`, `hidden lg:block`).

## 6. Safety, consent and eligibility UI that must survive

1. Age is optional, with "blank = safe mode" (`app/players/page.tsx:151`).
2. 18+ opt-in is a separate explicit checkbox, enabled only at age 18+, cleared when age drops
   (`players:157-201`; `setup:398-408`). The server also forces it false for minors.
3. Guests cap the session to Normal and the UI says so (`setup:160, 419`).
4. Group maturity cap: child or unknown = Normal, any teen = Teen, Adult only if all are verified adults. Higher
   modes disabled, with the reason (`setup:159-180, 531-576`); "Safety Cap" summary (`setup:905-908`).
5. Spicy locked outside Adult in setup (`setup:645-676`) and hidden in the mid-game drawer (`Stage:365`); stripped
   automatically when the cap drops (`setup:173-178, 541-546`).
6. Session max intensity 1-5 (`setup:580-592`); per-player intensity, physical-contact opt-out and private excluded
   topics (`players:169-219`).
7. Partners and spouses are labelled "(Confirmed)"; confirmation checkbox and unconfirmed warning icon
   (`players:285-295, 376-378`); unspecified pairs get universal prompts only (`setup:468-471, 510`). Today the
   checkbox is **on by default** and setup confirms from the dropdown alone: do not weaken further; better to ask.
8. Ineligible games disabled with "Requires N+ players" and pruned (`setup:182-197, 694-722`); offline alert.
9. Privacy handoff curtain before secret input (`Stage:511-528`); secrets never shown before reveal.
10. Always-available penalty-free Skip; discreet Decline with "Optional" contact notice
    (`Stage:609-613, 1184-1202`). Never say whose boundary applied.
11. Report prompt with reasons (`Stage:474-509`). Add visible confirmation.
12. Surprise mode reveals no upcoming moods (`setup:630-636`).
13. Never substitute a mood or age group; show the exhaustion message (server `prompt_text`, offline
    `pilotPack.ts:192-201`).
14. Offline is always Normal (`app/offline/page.tsx:44, 64`).
15. Draft playtest: no Approve/Rewrite/Reject when a real group is selected (`DraftReviewStudio.tsx:597`), restricted
    banner, consent wording.
16. Data export and deletion (add confirmation); "Private answers are never retained" (`history:56`).

Missing today: Decline, report and mood change are not available to room participants or offline.

## 7. Tests the redesign can break

CI (`.github/workflows/ci.yml`) runs lint, typecheck, vitest and build. **It does not run Playwright**, so e2e
breakage will not turn CI red; run it by hand.

`tests/e2e/afterhours.spec.ts` depends on:

| Selector or text | Lines |
|---|---|
| heading `/After Hours/` on `/home`, `/Game Library/` on `/games`; no horizontal overflow at 7 widths | 18-35 |
| placeholders `e.g. Aarav`, `e.g. 22`; button `/Save Player/`; `data-testid="player-card-name"` | 62-71 |
| buttons named by player; `^Next$` five times; `/Start Session/`; URL `/play/.+` | 74-84 |
| text `Round 1`, `Round 2`; `^TRUTH$`; `/Skip/` (must match exactly one button) | 87-103 |
| `Pause session`, heading `Session Paused`, `Resume`, `End session`, heading `Session Complete` | 107-114 |
| `/offline`: `/Start Offline Game/`, text `Offline Classic`, `/Next Round/` | 119-124 |
| `Spicy (18+)` disabled, `Mix Moods`, `Reckless`, `Adjust session moods`, `^surprise$`, `Apply Vibes` | 146-163 |
| placeholders `Name` (exact), `Age (optional)`, `Guest name`; label `Confirm 18+ Adult Mode opt-in`; `Add Player`, `Add Guest`, `Dev (adult)`, `adult.*18+ verified`, `Single Mood`, `Back`, `Most Likely To` disabled, `Never Have I Ever`; text `NORMAL`, `Single — funny`, `never_have_i_ever` | 172-216 |
| studio: `Open Draft Playtest Deck`, `Playtest group`, `Start 10s timer`, `role=timer`, dialog `Draft playtest`, `Optional playtest feedback`, group `Was it entertaining?`, `Send feedback`, `Feedback saved.` (skipped without fixture) | 219-232 |

The review text `never_have_i_ever` and the lowercase mood ids are technical strings the redesign should replace;
update the test with them. Vitest (`tests/unit/`) depends only on non-visual modules: engine parity with
`docs/games/parity_vectors.json`, `MOOD_CATALOGUE`, `pickOfflinePrompt`, `listOfflineGameDefinitions`, and manifest
name, short name, `display`, `background_color`. There are no component tests.

## 8. Accessibility

Contrast, computed with Tailwind v3 hex values (v4 uses oklch, so treat as approximate). The app uses dark-only
pale text shades in both themes, so **light theme is largely unreadable**:

| Light theme pair | Ratio |
|---|---|
| `violet-200` on selected violet chip | about 1.0:1 |
| `pink-100` on selected mood card | about 1.1:1 |
| `amber-300` warning on canvas | 1.3:1 |
| `teal-300` on white | 1.5:1 |
| `violet-300` on white | 1.9:1 |

Also white on `teal-600` is 3.7:1 (below 4.5 for small text). Dark secondary text is fine (8.9:1).

- Unlabelled controls: setup name, age, guest name, intensity slider, relationship select; room name; display
  token; voter and guesser selects; report select; Wrong Answers, Finish the Sentence, statement, secret and guess
  inputs (placeholder only). `players` labels are not linked with `htmlFor`.
- Toggle buttons have no `aria-pressed`/`aria-checked`; maturity, mood, rotation, length, device and theme state is
  colour only.
- QR overlay is not a dialog (no role, focus trap or Escape). The studio dialog has the role but no focus trap.
- `aria-live` sits on the whole keyed card, which remounts per status (`Stage:423-429`), so announcements are
  unreliable. Timers are not announced. Errors are mostly not `role="alert"`.
- Under 44 px: mood drawer chips 36, drawer buttons 38, voter select 36, report controls 40, studio controls 34-42,
  guest remove "x", checkboxes and radios 16, setup step dots 10 high (hidden on phones).
- No `h1` during gameplay, no skip link, no per-page titles, 10-11 px text in places. No custom focus style.
- Good: zoom is not blocked; reduced motion is handled in CSS and Motion; most primary buttons are 44 px or more.

## 9. Offline behaviour today

- `/offline` runs in memory with TypeScript engines: comma-separated names, one game, Normal only, no moods,
  intensity, relationships, profiles, groups, round limit, rotation, mixed play or history.
- The pack has 15 prompts: one per game, plus extras for Truth or Dare only, so cards repeat every round
  (`pilotPack.ts:37-147`). Calls pass only game and kind, so mood filters and `seenIds` are unused.
- Reload or back loses the game. `/sessions/sync-offline/` exists in the backend and the frontend never calls it.
- Stage gets no decline, pause, report, mood or room callbacks.
- `public/sw.js` is network-first; it precaches six HTML routes (not `/setup`, `/play`, `/settings`), caches
  same-origin assets only after use, ignores `/api/`, and falls back to `/home`. Cold offline start works only for
  what was already loaded.
- Online screens have no offline state: failed queries show empty lists (players "0"), mutations fail silently.

Release plan section 3 (12 games, 13 moods, relationships, restrictions, history, offline) therefore needs a new
local data layer and content engine, not an extension of this page. Put a data-access interface between screens
and `apiFetch` during the redesign so screens work against either.

## 10. Capacitor blockers

| Blocker | Where | What to do |
|---|---|---|
| `output: "standalone"` needs a Node server | `next.config.ts:4`, `frontend/Dockerfile` | Add an `output: "export"` build for Android (env switch), keep standalone for web. |
| `headers()` does not apply to a static export | `next.config.ts:5-16` | Set headers on the web host; add CSP in the app shell if wanted. |
| Dynamic routes with runtime ids cannot be pre-rendered | `app/play/[sessionId]`, `app/room/[code]`, `app/display/[code]` | Move to static routes with query parameters (`/play?id=`), behind Suspense. Update links, QR and tests. |
| Server `redirect` on `/` | `app/page.tsx` | Render Home at `/` or redirect on the client (verify in export). |
| Metadata route `manifest.ts`, `next/font/google` | `app/manifest.ts`, `app/layout.tsx:2-14` | Expected to work at build time; verify. |
| API and WS URLs derived from `window.location.hostname:8000` | `lib/api.ts:6`, `app/room/[code]/page.tsx:18-20` | Inside the app this resolves to the app's own localhost. Require build-time `NEXT_PUBLIC_API_URL` / `NEXT_PUBLIC_WS_URL` (HTTPS/WSS). |
| QR and TV links use `window.location.origin` | `app/play/[sessionId]/page.tsx:156, 167-171` | Use a configured public web URL. |
| Cookie session + CSRF | `lib/api.ts:69-80`, `settings.py:163-168` | `SameSite=Lax` cookies are not sent cross-site, and the API's `csrftoken` is not readable from the app origin. Use the existing JWT endpoints (`/auth/token/` with `guest:true`, `/refresh/`, `/revoke/`; `Authorization: Bearer`, `backend/apps/accounts`). Store tokens in secure storage. |
| CORS | `settings.py:151-161` | Add the app origin (`https://localhost` by default on Android) and the two room token headers (defect 4). |
| Full-page `<a href="/home">` | `Stage:178`, `play page:149` | Use `Link`; full reloads lose offline state. |
| Service worker | `AppProviders.tsx:29-31` | Do not register it inside the native app. |
| IndexedDB | `lib/offline-db.ts` | Works in a WebView but can be evicted and fails silently. Use SQLite or Preferences for the library, history and tokens. |
| Export via blob + `a.download` | `app/settings/page.tsx:52-61` | Use Filesystem/Share plugins. |
| Vibration, back button, safe areas | `Stage:99-105`, shell | Haptics plugin (or `VIBRATE` permission); handle hardware back (mid-game it must not drop the session); add top safe-area inset (only bottom is handled, `AppShell.tsx:99, 135`). |

Nothing else server-side blocks it: there are no route handlers, server actions, middleware, `rewrites()` or
`next/image`.

## 11. Suggested order

1. Fix defects 1-3, 7 and 9 (small, independent of styling).
2. Tokens that work in both themes, then shared primitives with labels, `aria-pressed` and dialog behaviour.
3. Data-access interface and static-export-friendly routes.
4. Split `GameplayStage` into a shell plus one component per game, driven by `allowed_actions`.
5. Home and setup flow, then the remaining screens. Update e2e selectors in the same commits.
