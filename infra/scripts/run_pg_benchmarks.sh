#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="${1:-infra/docker-compose.min.yml}"

echo "Waiting for Postgres & Redis..."
docker compose -f "$COMPOSE_FILE" up -d postgres redis
sleep 5

docker compose -f "$COMPOSE_FILE" run --rm backend python manage.py migrate --noinput
docker compose -f "$COMPOSE_FILE" run --rm backend python /app/../loadtest/benchmark_runner.py || true
echo "Benchmark run complete."
