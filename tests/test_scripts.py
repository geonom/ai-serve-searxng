"""setup.sh and run.sh: valid bash, SearXNG pinned to one full commit id, nothing installed outside this folder, the
server bound to this computer only."""
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent.parent
SETUP = (HERE / "setup.sh").read_text()
RUN = (HERE / "run.sh").read_text()


def test_bash_syntax():
    for name in ("setup.sh", "run.sh"):
        subprocess.run(["bash", "-n", str(HERE / name)], check=True)


def test_searxng_is_pinned_to_a_full_commit():
    m = re.search(r'SEARXNG_COMMIT="\$\{SEARXNG_COMMIT:-([0-9a-f]+)\}"', SETUP)
    assert m and len(m.group(1)) == 40
    assert 'SEARXNG_REPO="https://github.com/searxng/searxng.git"' in SETUP


def test_a_commit_given_by_hand_must_be_a_full_id(tmp_path):
    r = subprocess.run(["bash", str(HERE / "setup.sh")], env={"SEARXNG_COMMIT": "main", "PATH": "/usr/bin:/bin"},
                       capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode != 0 and "full commit id" in r.stderr


def test_nothing_needs_root_or_lands_outside_this_folder():
    for script in (SETUP, RUN):
        assert "sudo" not in script and "/usr/local" not in script and "pip install --user" not in script
        assert 'cd "$(dirname' in script


def test_the_server_listens_on_this_computer_only():
    assert "GRANIAN_HOST=127.0.0.1" in RUN and "SEARXNG_BIND_ADDRESS=127.0.0.1" in RUN
    assert "unset GRANIAN_PROCESS_NAME" in RUN    # the manifest's `match` finds the instance by its command line


def test_run_refuses_before_setup(tmp_path):
    (tmp_path / "run.sh").write_text(RUN)
    r = subprocess.run(["bash", str(tmp_path / "run.sh")], capture_output=True, text=True)
    assert r.returncode != 0 and "setup.sh" in r.stderr
