# Performance: before and after

2026-12-24. "Before" is [PERFORMANCE_BASELINE.md](PERFORMANCE_BASELINE.md) (commit `028ec44`, old screens). "After" is the
redesigned app with the fixes below, same PC, same scripts, same ports and database copy, production build. Page markers
in the scripts were updated for the new headings. All figures are milliseconds, median / p95.

## Changes

- Reads no longer wait for a login check when a workspace already exists; a 401/403 signs in again and retries.
- Players, groups, history and games are fetched while the app is idle.
- Build files are served from the service worker cache; the worker is off in development.
- "Back Home" is a client-side link.
- Card lookup no longer lets SQLite choose the wrong index (approval is checked in Python).
- A Truth or Dare round no longer draws (and uses up) a card before the player chooses.
- Covering index for the game library's approved counts.

## Server time per request (in-process)

| Request | Before | After |
|---|---|---|
| Next question, Never Have I Ever | 36.1 (39 queries) | 26.2 (38 queries) |
| Next question, Most Likely To | 38.1 (39 queries) | 25.7 (38 queries) |
| New Truth or Dare round | 49.6 (43 queries) | 16.9 (26 queries) |
| Game library counts | 14.4 | 4.1 |

Medians only. "After" was measured with a smaller script than the baseline's (4 players, 15 samples), so treat small
differences as noise.

## In the browser

| Case | Desktop before | Desktop after | Phone (4x slower CPU) before | Phone after |
|---|---|---|---|---|
| Next question, tap to painted | 66.6 / 77.9 | 51.4 / 54.7 | 75.3 / 89.2 | 62.7 / 70.7 |
| Results, "Back Home" | 97 / 131 | 63 / 71 | 223 / 296 | 112 / 166 |
| Game screen, warm load | 50 / 64 | 52 / 112 | 135 / 174 | 143 / 179 |

## Screen changes (median)

| Route | Desktop cached before, after | Phone cached before, after | Phone first visit before, after |
|---|---|---|---|
| Home | 7, 6 | 34, 36 | 150, 94 |
| Games | 8, 6 | 47, 33 | 87, 83 |
| Setup | 5, 5 | 25, 23 | 79, 61 |
| Players | 7, 7 | 31, 31 | 93, 73 |
| Groups | 5, 5 | 22, 28 | 49, 58 |
| History | 8, 11 | 42, 60 | 69, 99 |
| Settings | 4, 4 | 21, 23 | 67, 55 |

Every screen is inside the targets (cached 100, uncached 300). History and Groups became slower because the new screens
draw more (game emblems, player avatars).

## Full page loads (median, time until data is shown)

| Route | Desktop cold before, after | Phone cold before, after | Phone warm before, after |
|---|---|---|---|
| Home | 120, 112 | 470, 440 | 267, 230 |
| Setup | 83, 70 | 346, 351 | 199, 186 |
| Players | 91, 81 | 365, 352 | 196, 185 |
| Groups | 82, 94 | 331, 335 | 178, 177 |
| History | 81, 97 | 313, 338 | 170, 179 |

Cold loads barely changed: on this setup they are limited by the phone parsing JavaScript, not by the requests removed.
Games and Settings are left out because their new page markers no longer wait for the server, so the numbers are not
comparable.

## Not measured

- Frame rate, and time from tap to visual feedback (press states are CSS, but no figure was recorded).
- `next dev` after the changes. It is still several times slower than a production build; judge speed with
  `npm run build` and `npm start`.
- The Android app: see its own section once it has been measured on a device or emulator.
