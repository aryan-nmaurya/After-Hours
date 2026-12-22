# After Hours — Resource Optimization Report (4 GB & 8 GB Profiles)

## 1. Optimization Changes Implemented
- **PostgreSQL Connection Pooling & Health Checks (`afterhours/settings.py`):** Set `CONN_MAX_AGE=60` and `CONN_HEALTH_CHECKS=True` to reuse connections without exhausting Postgres `max_connections` (`80` on 4 GB, `200` on 8 GB).
- **Partial & Covering Indexes (`apps/content/models.py` + `0003_postgres_gin_indexes.py`):**
  - `idx_approved_retrieval` & `idx_approved_ordered_pool` (partial indexes covering `review_status='approved' AND is_synthetic=False`) keep index size small in RAM.
  - Conditional PostgreSQL GIN indexes on `mood_tags`, `topic_tags`, `allowed_relationships`, `prohibited_relationships`.
- **Redis Memory Bounding (`infra/docker-compose.min.yml` / `.rec.yml`):** Configured `--maxmemory 192mb` (4 GB VPS) / `512mb` (8 GB VPS) with `allkeys-lru` eviction and RDB/AOF disabled (`--save ""`) since authoritative exposure history lives in PostgreSQL.
- **Celery & Next.js Memory Caps:** `--max-tasks-per-child` recycles worker memory; `NODE_OPTIONS=--max-old-space-size=384` (4 GB) / `768` (8 GB) bounds V8 heap; Next.js `output: "standalone"` keeps frontend container footprint minimal.
- **Nginx Compression & Asset Caching (`infra/nginx/nginx.conf`):** Enabled gzip (`level/types`), immutable `1y` caching on `/_next/static/`, and `30r/s` API rate-limiting with `burst=60`.

## 2. Container Resource Allocations
- **Minimum (2 vCPU / 4 GB RAM — `infra/docker-compose.min.yml`):** Postgres `1024M`, Redis `256M`, Backend `1024M`, Celery `512M`, Frontend `512M`, Nginx `128M` (Total limits: `3,456M`, leaving ~`640M` OS headroom).
- **Recommended (4 vCPU / 8 GB RAM — `infra/docker-compose.rec.yml`):** Postgres `2560M`, Redis `640M`, Backend `2048M`, Celery `1024M`, Frontend `1024M`, Nginx `256M` (Total limits: `7,552M`, leaving ~`640M` OS headroom).

## 3. Measurement Status
Container CPU/RAM saturation under live Docker cgroup limits remains **unmeasured** on this host because Docker Desktop Linux Engine was unavailable; execute `docker stats` during `run_pg_benchmarks.sh` on the target VPS/Docker host to capture live container utilization.
