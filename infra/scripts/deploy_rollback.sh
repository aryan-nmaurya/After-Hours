#!/usr/bin/env bash
set -euo pipefail

TARGET_REF="${1:?Usage: deploy_rollback.sh <git-sha-or-tag> [compose_file]}"
COMPOSE_FILE="${2:-infra/docker-compose.min.yml}"

git fetch --all --tags
git checkout "$TARGET_REF"
docker compose -f "$COMPOSE_FILE" up -d --build
curl -fsS http://127.0.0.1/api/v1/health/
echo "Rollback/deploy verified at $TARGET_REF"
