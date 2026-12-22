# After Hours - implementation status

Updated 2026-12-22. English-only party game, 12 games.

## Question library (in progress)
| Category | Staged and model-reviewed | Target |
|---|---:|---:|
| Normal | 1,979 | 2,400 |
| Teenagers | 4,012 | 4,800 |
| Adults 18+ | 3,934 | 4,800 |
| Adult couples | 2,402 | 3,000 |
| Total (1 card has no category yet) | 12,328 | 15,000 |

- "Reviewed" means an AI reviewer kept the card. **No human playtest has been run.**
- Excel: `content/exports/after_hours_library_staged.xlsx` (local, not in git).
- Live local database: still the earlier 15,000 drafts plus 47 approved cards.

Still to do, in order: write and review the remaining cards; check repeats by meaning across the whole
library; check coverage by relationship type; import into the database and retire the old cards.

## Code
Code-level cleanup is done: see [docs/CLEANUP_REPORT.md](docs/CLEANUP_REPORT.md). Backend ruff clean and 152 tests
pass; frontend lint (0 warnings), type check, 6 unit tests and production build pass; 11 Playwright tests passed
on a scratch copy; `npm audit` reports 0 vulnerabilities.

Known and not fixed: the sound and haptics toggles do nothing; `infra/scripts/run_pg_benchmarks.sh` calls a file
missing from the image. PostgreSQL and Redis load testing and hosting are not done.

## Working on the library
    backend/.venv/Scripts/python.exe content/authored/library.py build
    backend/.venv/Scripts/python.exe content/authored/library.py status
    python content/authored/export.py
