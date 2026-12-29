#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if command -v docker &> /dev/null && docker compose version &> /dev/null; then
    COMPOSE_CMD=(docker compose)
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD=(docker-compose)
else
    echo "❌ Error: No se encontró Docker Compose." >&2
    exit 1
fi

TTY_FLAG=()
if [ ! -t 0 ]; then
    TTY_FLAG=(-T)
fi

exec "${COMPOSE_CMD[@]}" exec "${TTY_FLAG[@]}" middleware python -m app.manage_keys "$@"
