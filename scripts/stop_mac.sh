#!/usr/bin/env bash
# Stop and remove the FinAlly container. The finally-data volume is kept.
set -euo pipefail

docker stop finally >/dev/null 2>&1 || true
docker rm finally >/dev/null 2>&1 || true
echo "FinAlly stopped (data kept in volume finally-data)"
