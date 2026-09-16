#!/usr/bin/env bash
set -euo pipefail
mock_root="$(cd "$(dirname "$0")" && pwd)"
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  docker compose -f "$mock_root/docker-compose.yml" up -d --build
  for _ in $(seq 1 60); do
    if curl -fsS "http://127.0.0.1:${CUSTOMER_MOCK_PORT:-18080}/healthz" >/dev/null 2>&1; then break; fi
    sleep 1
  done
else
  echo 'Docker Compose is required to launch the PostgreSQL-backed customer fixture stack.' >&2
  exit 2
fi
CUSTOMER_MOCK_BASE_URL="http://127.0.0.1:${CUSTOMER_MOCK_PORT:-18080}" node "$mock_root/evaluation/smoke.mjs"
