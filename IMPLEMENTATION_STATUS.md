# After Hours - implementation status

Updated 2026-12-24. English-only party game, 12 games.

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
- Backend: ruff clean, 167 tests pass. Frontend: lint, type check, 7 unit tests, production build and 11 browser
  tests pass (the reviewer test needs its own fixture; it passed on 2026-12-23).
- Gameplay simulation on a copy of the playtest database: six kinds of group, each game, single, mixed and
  surprise moods; 3,923 rounds with no card outside the chosen moods. Next card: median 40 ms, 95th percentile
  91 ms (SQLite).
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
