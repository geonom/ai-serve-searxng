"""This plugin against ai-serve's own rules: its manifest must pass the gateway's manifest check
(backend/services/domain.py), bind this computer only and use the port ai-serve's search plugin asks by default.

The rules come from a checkout of ai-serve: AI_SERVE_CORE (the CI checks it out), else ../ai-serve-ui or ../ai-serve
next to this plugin. Without one the test is skipped."""
import importlib.util
import json
import os
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent


def _core():
    for c in (os.environ.get("AI_SERVE_CORE"), HERE.parent / "ai-serve-ui", HERE.parent / "ai-serve"):
        if c and (pathlib.Path(c) / "backend" / "services" / "domain.py").is_file():
            return pathlib.Path(c)
    return None


CORE = _core()
pytestmark = pytest.mark.skipif(CORE is None, reason="no ai-serve checkout (AI_SERVE_CORE) to take the rules from")


def _domain():
    spec = importlib.util.spec_from_file_location("ai_serve_services_domain", CORE / "backend/services/domain.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_manifest_passes_the_gateways_check():
    m = _domain().ServiceManifest.from_dict(json.loads((HERE / "llama-serve.service.json").read_text()), HERE)
    assert m.id == "searxng" and m.bind == "127.0.0.1" and m.ui is False and not m.provides
    assert m.port == 8888                       # ai-serve-search's default SEARXNG_URL
    assert m.command == ("./run.sh",) and m.health_path == "/healthz"


def test_settings_listen_where_the_manifest_says(tmp_path):
    import make_settings as M
    manifest = json.loads((HERE / "llama-serve.service.json").read_text())
    p = tmp_path / "settings.yml"
    M.write(p, port=manifest["port"])
    text = p.read_text()
    assert f"port: {manifest['port']}" in text and 'bind_address: "127.0.0.1"' in text
