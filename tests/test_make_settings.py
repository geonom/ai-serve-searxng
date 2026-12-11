"""settings.yml for a SearXNG only this computer uses: loopback, JSON on, no limiter, a random key kept on re-runs."""
import stat

import pytest
import yaml

import make_settings as M


def test_written_settings(tmp_path):
    p = tmp_path / "settings.yml"
    M.write(p)
    s = yaml.safe_load(p.read_text())
    assert s["use_default_settings"] is True
    assert s["server"]["bind_address"] == "127.0.0.1" and s["server"]["port"] == 8888
    assert s["server"]["limiter"] is False and s["server"]["public_instance"] is False
    assert s["search"]["formats"] == ["html", "json"]
    assert len(s["server"]["secret_key"]) == 64 and s["server"]["secret_key"] != "ultrasecretkey"
    assert stat.S_IMODE(p.stat().st_mode) == 0o600


def test_a_rerun_keeps_the_key(tmp_path):
    p = tmp_path / "settings.yml"
    M.write(p)
    first = yaml.safe_load(p.read_text())["server"]["secret_key"]
    M.write(p, port=8890)
    again = yaml.safe_load(p.read_text())
    assert again["server"]["secret_key"] == first and again["server"]["port"] == 8890


def test_two_installs_get_different_keys(tmp_path):
    a, b = tmp_path / "a.yml", tmp_path / "b.yml"
    M.write(a)
    M.write(b)
    assert M.existing_secret(a) != M.existing_secret(b)


def test_a_broken_old_key_is_replaced(tmp_path):
    p = tmp_path / "settings.yml"
    p.write_text('server:\n  secret_key: "ultrasecretkey"\n')
    M.write(p)
    assert len(M.existing_secret(p)) == 64


@pytest.mark.parametrize("port,secret", [(80, "a" * 64), (70000, "a" * 64), (8888, "short"), (8888, 'x"\n' * 30)])
def test_render_refuses_odd_values(port, secret):
    with pytest.raises(ValueError):
        M.render(port, secret)
