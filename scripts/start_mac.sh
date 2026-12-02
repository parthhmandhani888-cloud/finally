#!/usr/bin/env bash
# Start FinAlly in Docker. Usage: scripts/start_mac.sh [--build]
set -euo pipefail

cd "$(dirname "$0")/.."
IMAGE=finally
CONTAINER=finally
URL=http://localhost:8000

[ -f .env ] || { cp .env.example .env; echo "Created .env from .env.example"; }

if [ "${1:-}" = "--build" ] || ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  docker build -t "$IMAGE" .
fi

docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
docker run -d --name "$CONTAINER" -v finally-data:/app/db -p 8000:8000 --env-file .env "$IMAGE" >/dev/null

echo "FinAlly is running at $URL"
command -v open >/dev/null && open "$URL" || true
