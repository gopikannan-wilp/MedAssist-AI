#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")"

docker compose \
  --env-file .env.docker \
  up -d

echo
echo "Containers started."
echo "Swagger:   http://127.0.0.1:8000/docs"
echo "Health:    http://127.0.0.1:8000/health"
echo "Streamlit: http://127.0.0.1:8501"
