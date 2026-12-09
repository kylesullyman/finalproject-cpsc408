#!/bin/zsh
set -e
cd "$(dirname "$0")"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
if ! docker info >/dev/null 2>&1; then
  open -a Docker
  echo "Waiting for Docker..."
  for attempt in {1..60}; do
    docker info >/dev/null 2>&1 && break
    sleep 2
  done
fi
docker compose up -d --wait
.venv/bin/python -m scripts.prepare_demo
exec .venv/bin/python musicApp.py
