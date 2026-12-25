# After Hours

**An English-language social party game: 12 games for friends, couples, families and mixed groups.**

<img src="frontend/public/icons/icon-192.png" alt="After Hours icon" width="120">

## Get the Android app

Pass-the-phone **and** local Wi-Fi / hotspot Multi Phone play with all 12 games and 15,000 simplified plain-English cards — no internet or cloud server needed:
**[download the latest release](https://github.com/aryan-nmaurya/After-Hours/releases/latest)**.
Install steps and how it is built: [docs/ANDROID.md](docs/ANDROID.md).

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

15,000 cards: 2,400 family, 4,800 teen, 4,800 adult and 3,000 for adult couples. They are written and reviewed
offline, imported as **drafts**, and only **approved** cards can be played.

### Turn the library on

In `backend`, with the virtual environment active:

```powershell
python manage.py createsuperuser
```
```powershell
python manage.py approve_library --reviewer YOUR_NAME --sample 60
```

The second command changes nothing: it runs every safety check, prints a sample to read and the number of cards
that would be approved. When you are happy, run it again with that number:

```powershell
python manage.py approve_library --reviewer YOUR_NAME --commit --confirm NUMBER
```

Approve one group at a time with `--category normal|teen|adult|couples`. Each approval is recorded with your name
and a batch id; `--revoke BATCH --commit` puts that batch back to draft. Cards with an open player report, or that
fail any check, stay drafts.

### Rebuild or extend it

| Path | Holds |
|---|---|
| `content/authored/batches` | earlier authored question files |
| `content/staging` | written cards, reviewer verdicts and repeat verdicts |
| `content/authored/library.py` | `build`, `review`, `pairs`, `sweep`, `select`, `status` |
| `content/authored/semantic.py` | meaning-level repeat audit (needs `fastembed` in its own virtual environment) |
| `content/authored/apply.py` | loads the selected library; `--commit`, `--report` |
| `content/authored/export.py` | writes the Excel workbook to `content/exports` (needs `openpyxl`) |

Third-party source evaluated: `itsbrunodev/party-game-sentences` (MIT), licence kept in `content/external`.

## Documentation
[Status](IMPLEMENTATION_STATUS.md) · [Deployment](docs/DEPLOYMENT_GUIDE.md) · [Architecture](docs/SYSTEM_ARCHITECTURE.md) · [API](docs/openapi.yaml) · [Content report](docs/CONTENT_REPORT.md) · [Cleanup report](docs/CLEANUP_REPORT.md)
