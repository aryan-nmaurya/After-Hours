# After Hours — Deployment Guide

## 1. Local Development
### Option A: Full Stack via Docker Compose
1. Copy `.env.example` to `.env`.
2. Run `docker compose -f infra/docker-compose.yml up --build`.
3. Services: `postgres` (5432), `redis` (6379), `backend` (8000, Daphne/ASGI + migrations + pilot seed), `frontend` (3000).

### Option B: Direct Local Processes (Fast Dev / No Docker)
1. Backend: `cd backend && python -m venv .venv && .venv/Scripts/activate && pip install -r requirements.txt && python manage.py migrate && python manage.py seed_pilot_content && python manage.py runserver`
2. Frontend: `cd frontend && npm install && npm run dev`

## 2. Production Topology
- Nginx TLS reverse proxy -> Next.js standalone server (`/`) + Django ASGI/Daphne (`/api`, `/ws`, `/admin`).
- PostgreSQL managed/primary with automated daily backups and restore drill script (`infra/scripts/backup_restore_check.sh`).
- Redis for Channels pubsub and caching (including rate limiting).
- Health endpoints: `GET /api/v1/health/` (verifies DB + cache readiness).
