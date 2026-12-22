# After Hours - implementation status

Updated 2026-12-22. English-only party game, 12 games.

## Question library
- Target: 15,000 (normal 2,400, teens 4,800, adults 4,800, adult couples 3,000).
- Staged and model-reviewed: 3,076. Awaiting review: 456. Not finished.
- Live local database: still the earlier 15,000 drafts plus 47 approved cards; not yet replaced.
- No human playtest has been run.

## Working on the library
    backend/.venv/Scripts/python.exe content/authored/library.py build
    backend/.venv/Scripts/python.exe content/authored/library.py status
    python content/authored/export.py

Cards in progress live in `content/staging`; earlier authored shards in `content/authored/batches`.

## Not done
- Code-level cleanup: unused code, the optional Gemini pipeline, unused dependencies.
- PostgreSQL and Redis load test, hosting.

Removed plans and reports remain in git history (commit fccb790).
