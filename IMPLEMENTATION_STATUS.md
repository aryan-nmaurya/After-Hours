# After Hours - implementation status

Updated 2026-12-23. English-only party game, 12 games.

## Question library: complete, waiting for your approval
| Category | Cards |
|---|---:|
| Normal | 2,400 |
| Teenagers | 4,800 |
| Adults 18+ | 4,800 |
| Adult couples | 3,000 |
| **Total** | **15,000** |

- 14,953 are **drafts**; 47 are approved and playable. Approve with `manage.py approve_library` (see README).
- Reviewed by AI reviewers only. **No human playtest has been run.**
- Coverage, safety and duplicate figures: [docs/CONTENT_REPORT.md](docs/CONTENT_REPORT.md).
- Excel: `content/exports/after_hours_library.xlsx` (local, not in git).

## Verification (2026-12-23)
- Backend: ruff clean, 157 tests pass, no missing migrations. Frontend: lint, type check, 6 unit tests,
  production build and 11 of 11 browser tests pass.
- Gameplay simulation on a database copy with the library approved: six kinds of group, each of the 12 games,
  mixed games and each mood; 3,267 mixed and mood cards with no repeats in any 150-card session, no unfilled
  names and no restricted card. Next card: median 41 ms, 95th percentile 77 ms (SQLite).
- Bulk approval of 14,953 cards took under 4 seconds on a copy and was revoked cleanly.
- Security: `pip` packages checked against OSV and `npm audit` report no known vulnerabilities; production
  refuses to start with a missing or default secret key.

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
