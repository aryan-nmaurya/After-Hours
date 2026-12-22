#!/usr/bin/env bash
set -euo pipefail

BACKUP_FILE="${1:?Usage: restore.sh <backup.sql.gz> [compose_file]}"
COMPOSE_FILE="${2:-infra/docker-compose.min.yml}"

gunzip -c "$BACKUP_FILE" | docker compose -f "$COMPOSE_FILE" exec -T postgres psql -U afterhours -d afterhours
echo "Restore completed from $BACKUP_FILE"
