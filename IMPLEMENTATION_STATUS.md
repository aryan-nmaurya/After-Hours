# After Hours - implementation status

Updated 2026-12-22. English-only party game, 12 games.

## Question library (nearly complete)
| Category | In the database | Target |
|---|---:|---:|
| Normal | 2,324 | 2,400 |
| Teenagers | 4,824 | 4,800 |
| Adults 18+ | 4,656 | 4,800 |
| Adult couples | 3,043 | 3,000 |
| Total | 14,847 | 15,000 |

- Imported as **drafts** (plus the 47 approved cards, which are included above and unchanged). 14,191 replaced
  drafts are retired, not deleted. Only approved cards are playable.
- "Reviewed" means an AI reviewer kept the card. **No human playtest has been run.**
- Coverage, safety and duplicate figures: [docs/CONTENT_REPORT.md](docs/CONTENT_REPORT.md).
- Excel: `content/exports/after_hours_library_staged.xlsx` (local, not in git).
- All 12 games were played 40 rounds each with four group types on a copy of the database with drafts marked
  approved: no repeats, no restricted cards, about 38 ms per card.

Still to do: judge `content/staging/repeats/cards_014.txt` (922 possible repeats), add about 400 cards, hold
back the excess in teenagers and couples so each category is exact, re-run `apply.py --commit` and `--report`.
Thin: subgroup cards (7) and intensity 5 (about 60).

## Code
Code-level cleanup is done: see [docs/CLEANUP_REPORT.md](docs/CLEANUP_REPORT.md). Backend ruff clean and 152 tests
pass; frontend lint (0 warnings), type check, 6 unit tests and production build pass; 11 Playwright tests passed
on a scratch copy; `npm audit` reports 0 vulnerabilities.

PostgreSQL and Redis load testing and hosting are not done.

## Working on the library
    backend/.venv/Scripts/python.exe content/authored/library.py build
    backend/.venv/Scripts/python.exe content/authored/library.py status
    python content/authored/export.py
    backend/.venv/Scripts/python.exe content/authored/apply.py --commit
    backend/.venv/Scripts/python.exe content/authored/apply.py --report
