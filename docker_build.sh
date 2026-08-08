#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")"

command -v docker >/dev/null 2>&1 || {
  echo "ERROR: Docker is not installed."
  exit 1
}

docker info >/dev/null 2>&1 || {
  echo "ERROR: Docker Desktop is not running."
  exit 1
}

echo "Building MediAssist API and frontend images..."
docker compose \
  --env-file .env.docker \
  build \
  --no-cache

echo
echo "Docker build completed successfully."
