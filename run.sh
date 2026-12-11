#!/usr/bin/env bash
# Starts SearXNG on this computer only (ai-serve starts it through its manifest; by hand: ./run.sh). Granian is the
# server SearXNG's own container uses.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ -x .venv/bin/granian ] && [ -f settings.yml ] && [ -d searxng/searx ] || { echo "Run ./setup.sh first." >&2; exit 1; }
export SEARXNG_SETTINGS_PATH="$PWD/settings.yml"
export SEARXNG_BIND_ADDRESS=127.0.0.1 SEARXNG_PORT="${PORT:-8888}"
export GRANIAN_INTERFACE=wsgi GRANIAN_HOST=127.0.0.1 GRANIAN_PORT="${PORT:-8888}" GRANIAN_WEBSOCKETS=false
export GRANIAN_BLOCKING_THREADS=4
unset GRANIAN_PROCESS_NAME              # keep the command line ai-serve recognises the instance by
cd searxng
exec ../.venv/bin/granian searx.webapp:app
