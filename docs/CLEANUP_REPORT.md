# Code cleanup report (2026-12-22, not committed)

## Removed
- **Paid LLM pipeline:** gateway, pipelines, schemas, estimator, blind-eval serializer, four commands, Celery and its only task, `GEMINI_*` settings and env vars, critic panels and the "Run Gemini Batch Job" form.
- **Hindi/Hinglish paths:** retired-card handling, Hinglish dedup phrases (same result on all 15,474 cards), locale stripping and parameters.
- **Dead or duplicate code:** a second card selector used only by tests, a write-only cache buffer, duplicate profile and maturity-cap helpers, small unused items. The session simulator moved into its test.
- **Docs:** pipeline architecture doc deleted; others and `openapi.yaml` updated.

## Endpoints removed (none had a frontend caller after cleanup)
| Endpoint | Evidence |
|---|---|
| `GET/POST /admin/generation-jobs/` | only caller was the Gemini form; POST always returned 409 |
| `GET /admin/generation-estimate/` | priced Gemini runs |
| `POST /relationships/` | returned 500 |
| `PUT/PATCH /relationships/{id}/` | PATCH accepted another user's player |
| `PUT /sessions/{id}/` | set adult mode and ACTIVE with a 10-year-old seated |

`quality-overview` no longer returns `evaluation_summary`.

## Kept although removable-looking
- Pipeline models and `Vote` (no schema changes); `gemini` provenance values (existing rows).
- Mobile endpoints (auth tokens, login/logout, sync, room ready) and admin cluster/report tools.
- `LEGACY_MOOD_ALIASES` (keeps "mature" adult-only) and the Devanagari import guard.
- `external_gemini_calls_used` in the content manifest.
- Offline mood/seen filtering (only tests use it).
- Two quality docs marked historical; they still mention Hinglish.

## Dependencies
Python: removed `google-genai`, `celery`; added `PyJWT` (imported but unlisted).
npm: removed `react-hook-form`, `@hookform/resolvers`, `zod`, `@vitejs/plugin-react`; added `@eslint/eslintrc` (same reason).

## Size (excluding `content/` and this report)
| | before | after |
|---|---|---|
| Files / lines | 304 / 37,950 | 288 / 33,681 |
| Backend code lines | 16,709 | 13,342 |
| Frontend code lines | 7,436 | 7,366 |

## Verification
```
ruff: All checks passed
pytest: 152 passed
makemigrations --check: No changes detected
npm run lint: 0 warnings (was 6); typecheck: clean; vitest: 6 passed
playwright: 11 passed (scratch copy, throwaway database)
```
Also passed: fresh-venv pytest, clean `npm ci`. Not run: `npm run build`.

Tests went 211 to 152: 53 variants exercised the deleted selector (same cases still run on the live engine), 8 tested removed code, 2 were added.

## Please check
- **Offline page:** the lint warnings came from missing inputs. I added a players field and game picker rather than deleting the state.
- **Old retired-language rounds** (9 open locally) now allow normal actions, not only Skip.
- **Deploys:** use `--remove-orphans` to drop the old Celery container.
- Local `.env` still has unused `GEMINI_*` lines; delete them and revoke the key.
- Run `npm install` to prune local packages.
- Fixed afterwards: the sound/haptics toggles that had no effect and the broken `run_pg_benchmarks.sh` were removed.

## Follow-up, 2026-12-23
- Removed: the sound and haptics switches (they did nothing), `infra/scripts/run_pg_benchmarks.sh` (it called a
  file missing from the image), and the reading copies in `content/staging/review` and `repeats` (verdicts and
  id maps stay).
- Upgraded `pytest` to 9, `pytest-asyncio` to 1, `vitest` and `jsdom` to their latest releases to clear known
  vulnerabilities.
- Added: `manage.py approve_library` with tests; order-independent relationship lookup with a test; a guard
  against starting production with a default secret key.
