# After Hours

**An English-language social party game: 12 games for friends, couples, families and mixed groups.**

## Stack
- **Frontend:** Next.js (App Router, TypeScript), Tailwind CSS v4, Motion, Zustand, TanStack Query, Vitest, Playwright
- **Backend:** Django, Django REST Framework, Channels, Pydantic, Pytest. SQLite locally; PostgreSQL and Redis in production
- **Infrastructure:** Docker Compose (`infra/`), Nginx, GitHub Actions CI

The database is not in git. No paid AI service is used at run time.

## Run locally

Backend (port 8000):

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_pilot_content
python manage.py runserver
```

Frontend (port 3000):

```powershell
cd frontend
npm install
npm run dev
```

## Checks

```powershell
cd backend
ruff check .
pytest
```

```powershell
cd frontend
npm run lint
npm run typecheck
npm test
npm run build
npm run test:e2e
```

## Question library

Cards are written and reviewed offline, then imported with `manage.py import_authored_jsonl`.
Only approved cards are playable.

| Path | Holds |
|---|---|
| `content/authored/batches` | earlier authored question files |
| `content/staging` | the library rebuild in progress: written cards and review results |
| `content/authored/library.py` | `build`, `review N`, `status` for the rebuild |
| `content/authored/export.py` | writes the Excel workbook to `content/exports` (needs `openpyxl`) |

Third-party source: `itsbrunodev/party-game-sentences` (MIT), licence kept in `content/external`.

## Documentation
[Status](IMPLEMENTATION_STATUS.md) · [Deployment](docs/DEPLOYMENT_GUIDE.md) · [Architecture](docs/SYSTEM_ARCHITECTURE.md) · [API](docs/openapi.yaml) · [Cleanup report](docs/CLEANUP_REPORT.md)
