#!/usr/bin/env bash
# Installs SearXNG (https://github.com/searxng/searxng, AGPL-3.0) into this folder: its code at the version below,
# its own Python environment (.venv) and a settings.yml for use on this computer only (make_settings.py). No Docker,
# no root, nothing outside this folder. Needs git and uv (or python3 >= 3.10 with venv). Re-running is fine and keeps
# the settings' secret key; it also moves SearXNG to the version below.
set -euo pipefail
cd "$(dirname "$0")"

SEARXNG_REPO="https://github.com/searxng/searxng.git"
# The version this plugin was set up and tested with (SearXNG publishes no releases, only commits). Raise it after
# trying a newer one: SEARXNG_COMMIT=<full commit id> ./setup.sh, then the checks in README.
SEARXNG_COMMIT="${SEARXNG_COMMIT:-41017942909eb759cf3f0ed820d7b8001582ef0a}"
[[ "$SEARXNG_COMMIT" =~ ^[0-9a-f]{40}$ ]] || { echo "SEARXNG_COMMIT must be a full commit id" >&2; exit 1; }

command -v git >/dev/null || { echo "git is needed (macOS: xcode-select --install)" >&2; exit 1; }

echo "SearXNG: fetching version ${SEARXNG_COMMIT:0:12} ..."
if [ ! -d searxng/.git ]; then
    rm -rf searxng.part && git init -q searxng.part
    git -C searxng.part remote add origin "$SEARXNG_REPO"
    git -C searxng.part fetch -q --depth 1 origin "$SEARXNG_COMMIT"
    git -C searxng.part checkout -q --detach FETCH_HEAD
    mv searxng.part searxng
else
    git -C searxng fetch -q --depth 1 origin "$SEARXNG_COMMIT"
    git -C searxng checkout -q --detach FETCH_HEAD
fi

echo "SearXNG: installing its Python packages ..."
if command -v uv >/dev/null; then
    [ -x .venv/bin/python ] || uv venv -q --python 3.12 .venv
    uv pip install -q --python .venv/bin/python -r searxng/requirements.txt -r searxng/requirements-server.txt
else
    python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' \
        || { echo "python3 >= 3.10 is needed (or install uv: https://docs.astral.sh/uv/)" >&2; exit 1; }
    [ -x .venv/bin/python ] || python3 -m venv .venv
    .venv/bin/pip install -q -r searxng/requirements.txt -r searxng/requirements-server.txt
fi

.venv/bin/python make_settings.py settings.yml "${SEARXNG_PORT:-8888}"
echo "ready -- ai-serve starts SearXNG when its search plugin needs it (http://127.0.0.1:${SEARXNG_PORT:-8888})"
