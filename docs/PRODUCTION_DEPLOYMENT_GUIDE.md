# After Hours — Production Deployment Guide (Single-VPS 4 GB & 8 GB)

## 1. Architecture
`Cloudflare (TLS/CDN/DDoS) -> Nginx (:80, gzip, rate limit, security headers) -> Next.js Standalone (:3000) + Django Daphne ASGI (:8000) <-> PostgreSQL 16 + Redis 7 + Celery Worker`.

## 2. Server Profiles
| Resource | Minimum Profile (`infra/docker-compose.min.yml`) | Recommended Profile (`infra/docker-compose.rec.yml`) |
|---|---|---|
| **Host Specs** | 2 vCPU / 4 GB RAM | 4 vCPU / 8 GB RAM |
| **PostgreSQL 16** | `shared_buffers=256MB`, `effective_cache_size=768MB`, `max_connections=80`, limit `1024M` | `shared_buffers=1GB`, `effective_cache_size=3GB`, `max_connections=200`, limit `2560M` |
| **Redis 7** | `maxmemory 192mb` (`allkeys-lru`), limit `256M` | `maxmemory 512mb` (`allkeys-lru`), limit `640M` |
| **Backend (Daphne)** | `0.60 CPU`, `1024M` | `1.0 CPU`, `2048M` |
| **Celery Worker** | `--concurrency=1`, `512M` | `--concurrency=2`, `1024M` |
| **Frontend (Next.js)** | `NODE_OPTIONS=--max-old-space-size=384`, `512M` | `NODE_OPTIONS=--max-old-space-size=768`, `1024M` |

## 3. Initial Deploy & Operations
1. Provision Ubuntu 24.04 VPS (configurable host), install Docker Engine + Compose plugin, configure Cloudflare DNS + Full (Strict) TLS proxy.
2. Copy `.env.example` to `.env`, set strong `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`.
3. Launch:
   `docker compose -f infra/docker-compose.min.yml up -d --build` (or `.rec.yml`)
4. Seed initial curated pilot content:
   `docker compose -f infra/docker-compose.min.yml exec backend python manage.py seed_pilot_content`
5. Verify health: `curl -fsS https://<domain>/api/v1/health/`.
6. **Automated Backups (cron):** `0 3 * * * /opt/afterhours/infra/scripts/backup.sh infra/docker-compose.min.yml` (retains 14 compressed daily dumps).
7. **Restore Drill:** `./infra/scripts/restore.sh backups/afterhours_YYYYMMDD.sql.gz`
8. **Rollback:** `./infra/scripts/deploy_rollback.sh <previous-git-sha> infra/docker-compose.min.yml`
