# After Hours - implementation status

Updated 2026-12-25. English-only party game, 12 games.

## Major overhaul (1.1.0, 2026-12-25)
- **UI/UX & Turn Clarity**: Dedicated `TurnBanner` (large avatar, accent color + name, `YOUR TURN` / `[NAME]'S TURN` / pair / group / voting / couple-vs-couple badges) and skippable `TurnSplash` transitions between rounds. Every one of the 12 games has upgraded interaction cues, step progress pills (`Write -> Guess -> Reveal`), vote progress bars, urgent countdown rings, and instant pick feedback.
- **Simplified 15,000-Question Library**: Audited all 15,000 approved cards and updated 713 cards (40 hand-rewritten, 673 phrase/word simplified) to plain everyday English suitable for Grade 5-7 and second-language readers. Zero exact normalized duplicates; exact quotas preserved (2,400 normal / 4,800 teen / 4,800 adult / 3,000 couples). Report: [docs/CONTENT_SIMPLIFICATION_REPORT.md](docs/CONTENT_SIMPLIFICATION_REPORT.md). Updated Excel export written to `content/exports/after_hours_library.xlsx`.
- **Local Wi-Fi / Hotspot Multi Phone Multiplayer**: Added native Android host-authoritative embedded RFC 6455 WebSocket + HTTP server (`LanServer.java`, `LanClient.java`, `LanDiscovery.java`, `LanMultiplayerPlugin.java`), NSD/mDNS room discovery, QR code invites (`afterhours://join?...`), manual IP fallback, reconnect tokens, per-viewer secret/vote sanitization (`lan_filter.py`), and automatic maturity capping when younger/unverified players join. Zero cloud or internet required.
- **Setup & Home**: Prominent **Single Phone** vs **Multi Phone** mode selection on Home and Setup, plus one-tap **Quick Play** with safe defaults and plain-English mood taglines.
- **Measured Performance (SQLite, 15k simplified library)**: Next round median **24.0 ms**, p95 **53.3 ms** (210 rounds across normal/teen/adult, 0 errors); LAN privacy sanitizer median **0.53 ms**.

## Final transformation (2026-12-24)
- Redesigned web app: one design system, a colour world and its own interaction for each of the 12 games, three-step
  setup, light and dark. The defects in [docs/UI_AUDIT.md](docs/UI_AUDIT.md) section 0 are fixed.
- Speed: before and after in [docs/PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md).
- Android app 1.0.0, fully offline: [docs/ANDROID.md](docs/ANDROID.md) lists what was verified and what was not.
- The APK carries the 15,000 cards, approved in the playtest copy only. **The owner has not run the approval on the
  real database.**
- Plan and owner decisions: [docs/RELEASE_PLAN.md](docs/RELEASE_PLAN.md).

## Question library: complete, waiting for your approval
| Category | Cards |
|---|---:|
| Normal | 2,400 |
| Teenagers | 4,800 |
| Adults 18+ | 4,800 |
| Adult couples | 3,000 |
| **Total** | **15,000** |

- In `backend/db.sqlite3`, 14,953 are **drafts** and 47 are approved. Approve with `manage.py approve_library` (see README).
- 53 of the 15,000 are hand-curated: the 47 approved ones plus 6 reworded ones that are drafts again until
  re-approved. The other 14,947 are agent-written.
- `backend/playtest.sqlite3` is a local copy with all 15,000 approved, for playtesting only.
- Reviewed by AI reviewers only. **No human playtest has been run.**
- Coverage, safety and duplicate figures: [docs/CONTENT_REPORT.md](docs/CONTENT_REPORT.md).
- Excel: `content/exports/after_hours_library.xlsx` (local, not in git).

## Verification (2026-12-24)
- Backend: ruff clean, 178 tests pass. Frontend: lint, type check, 7 unit tests, production build and 15 browser
  tests pass (the reviewer test needs its own fixture; it passed on 2026-12-23).
- Android: 20 of 20 automated flows on an emulator in airplane mode.
- Gameplay simulation on a copy of the playtest database: six kinds of group, each game, single, mixed and
  surprise moods; 3,923 rounds with no card outside the chosen moods. Next card: median 36 ms, 95th percentile
  73 ms (SQLite).
- Bulk approval and revoke tested on a copy.
- Security (2026-12-23): no known vulnerabilities from OSV or `npm audit`; production refuses a default secret key.

## Mood behaviour (2026-12-24)
- Cards are drawn from the whole eligible library, filtered by mood before anything else (it used to look at the
  first 500 per game).
- Single and mix moods deal only the chosen moods; Surprise rotates through every mood the room allows.
- A mixed session passes over a game with nothing left in the chosen moods. When no chosen game has a card, the
  screen says so. An 18+ mood in a younger room is refused, never swapped.
- Offline mode no longer substitutes another mood or age group.
- Some pairs are not allowed by design (for example Deep in Most Likely To). With relatives in the room, Spicy
  and Romantic may have no card in any game.

## Fixed on 2026-12-23
- Family protection was skipped for relationship pairs stored in reverse order (14 older rows in the local
  database, 5 of them sibling pairs). The lookup now works in either order.

## Still open
- Human playtest, and your approval of the cards.
- PostgreSQL and Redis load test (no Docker engine on this PC) and hosting.
- A deployment needs `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false` and `DJANGO_ALLOWED_HOSTS` set.
- Most Likely To needs three or more players, so two-player rooms have the other games only.

## Working on the library
    backend/.venv/Scripts/python.exe content/authored/library.py build
    backend/.venv/Scripts/python.exe content/authored/library.py select
    backend/.venv/Scripts/python.exe content/authored/apply.py --commit
    backend/.venv/Scripts/python.exe content/authored/apply.py --report
    python content/authored/export.py
