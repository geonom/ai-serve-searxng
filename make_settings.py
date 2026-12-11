"""Writes SearXNG's settings.yml for a search engine only this computer uses (setup.sh calls it). Stdlib only.

What it sets and why (everything else stays SearXNG's default, `use_default_settings: true`):
- listens on 127.0.0.1 only -- nothing outside this computer reaches it;
- JSON output on -- ai-serve's search plugin reads results as JSON (off by default in SearXNG);
- limiter and public-instance features off -- they guard public servers against bots and would slow down the one
  program here that asks;
- a random secret_key -- SearXNG refuses its built-in placeholder; an existing key is kept on a re-run.
Tests: tests/test_make_settings.py."""
from __future__ import annotations

import re
import secrets
import sys
from pathlib import Path

TEMPLATE = """\
# Written by ai-serve-searxng's setup.sh (make_settings.py). Re-running setup keeps the secret_key.
use_default_settings: true
general:
  instance_name: "SearXNG (ai-serve)"
server:
  bind_address: "127.0.0.1"
  port: {port}
  secret_key: "{secret}"
  limiter: false
  public_instance: false
  image_proxy: false
search:
  safe_search: 1
  formats:
    - html
    - json
"""
_KEY = re.compile(r'^\s*secret_key:\s*"([0-9a-f]{64})"\s*$', re.M)


def existing_secret(path: Path) -> str | None:
    try:
        m = _KEY.search(path.read_text(encoding="utf-8"))
    except OSError:
        return None
    return m.group(1) if m else None


def render(port: int, secret: str) -> str:
    if not 1024 <= port <= 65535:
        raise ValueError("port: 1024 to 65535")
    if not re.fullmatch(r"[0-9a-f]{64}", secret):
        raise ValueError("secret: 64 hex characters")
    return TEMPLATE.format(port=port, secret=secret)


def write(path: Path, port: int = 8888) -> None:
    secret = existing_secret(path) or secrets.token_hex(32)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(render(port, secret), encoding="utf-8")
    tmp.chmod(0o600)                      # the key signs SearXNG's cookies: for this account only
    tmp.replace(path)


if __name__ == "__main__":
    write(Path(sys.argv[1] if len(sys.argv) > 1 else "settings.yml"), int(sys.argv[2]) if len(sys.argv) > 2 else 8888)
