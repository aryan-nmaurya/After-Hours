#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="${1:-infra/docker-compose.min.yml}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
mkdir -p "$BACKUP_DIR"

STAMP="$(date +%Y%m%d_%H%M%S)"
OUT_FILE="${BACKUP_DIR}/afterhours_${STAMP}.sql.gz"

docker compose -f "$COMPOSE_FILE" exec -T postgres pg_dump -U afterhours afterhours | gzip > "$OUT_FILE"
echo "Created compressed PostgreSQL backup: $OUT_FILE ($(wc -c < "$OUT_FILE") bytes)"

# Retain last 14 daily backups
ls -1t "${BACKUP_DIR}"/afterhours_*.sql.gz | tail -n +15 | xargs -r rm -f
