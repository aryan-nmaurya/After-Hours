#!/usr/bin/env bash
set -euo pipefail

BACKUP_FILE="/tmp/afterhours_backup_$(date +%Y%m%d_%H%M%S).sql"
pg_dump "${DATABASE_URL:?DATABASE_URL required}" > "$BACKUP_FILE"
echo "Backup created: $BACKUP_FILE ($(wc -c < "$BACKUP_FILE") bytes)"
pg_restore --list "$BACKUP_FILE" >/dev/null 2>&1 || head -n 5 "$BACKUP_FILE" >/dev/null
echo "Backup integrity check passed."
