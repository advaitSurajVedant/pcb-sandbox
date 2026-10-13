"""scoreboard/tools/e7_compare.py: e7's comparison comes from fdd5eef's blob in git, never from the live eval/ tree
(pcb-sy38 step 0). No test here reads HEAD or the working files of eval/."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("e7_compare", ROOT / "scoreboard/tools/e7_compare.py")
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)


def test_the_pin_is_the_blob_git_holds_at_e7s_release_commit():
    assert (E.RELEASE, E.RELEASE_COMMIT, E.PATH) == ("e7", "fdd5eef", "eval/compare.py")
    r = subprocess.run(["git", "rev-parse", f"{E.RELEASE_COMMIT}:{E.PATH}"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() == E.BLOB == "862a345975ba8ca01c37fc1f9381cca435272440"
    assert E.blob_id(E.source()) == E.BLOB


def test_blob_id_is_gits_own():
    for data in (b"", b"x\n", b"\x00\xff" * 100):
        want = subprocess.run(["git", "hash-object", "--stdin"], input=data, capture_output=True, check=True).stdout
        assert E.blob_id(data) == want.decode().strip()


def test_load_gives_one_module_that_is_not_the_trees():
    mod = E.load()
    assert mod is E.load() and mod.__name__ == E.NAME != "eval.compare" and callable(mod.decide)
    assert mod is not sys.modules.get("eval.compare")
    assert not Path(mod.__file__).is_relative_to(ROOT)
    assert mod.E7_SOURCE == {"release": "e7", "commit": "fdd5eef", "path": "eval/compare.py", "blob": E.BLOB}


def test_other_bytes_or_no_repository_stop(tmp_path, monkeypatch):
    with pytest.raises(RuntimeError, match="git gives no"):
        E.source(tmp_path)  # no repository there
    monkeypatch.setattr(E, "BLOB", "0" * 40)
    with pytest.raises(RuntimeError, match="blob id"):
        E.source()
    monkeypatch.delitem(sys.modules, E.NAME, raising=False)  # put back after the test
    with pytest.raises(RuntimeError, match="blob id"):
        E.load()
    assert E.NAME not in sys.modules
