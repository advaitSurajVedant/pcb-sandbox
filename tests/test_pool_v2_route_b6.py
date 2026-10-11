"""--set b6 of scripts/pool_v2_route.py (pcb-i2xa): default behaviour unchanged, b6 writes only under pool-v2-b6."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts/pool_v2_route.py"
OLD = ["pool-v2-route", "pool-v2-route-b", "pool-v2-grid"]


def run(*a):
    return subprocess.run([sys.executable, str(SCRIPT), *a], capture_output=True, text=True, cwd=ROOT, timeout=120)


def snapshot():
    snap = {}
    for d in OLD:
        for p in (ROOT / "runs/builder" / d).rglob("*"):
            if p.is_file():
                st = p.stat()
                snap[str(p)] = (st.st_mtime_ns, st.st_size)
    return snap


def test_default_list_and_check_unchanged():
    ids = [l.split("\t")[0] for l in (ROOT / "runs/builder/pool-v2-route/boards.txt").read_text().splitlines()]
    assert run("list").stdout.split() == ids
    j = json.loads(run("check").stdout.strip().splitlines()[-1])
    assert j["n"] == len(ids) == 31 and j["sha_ok"] == 31


def test_b6_paths_stay_under_b6():
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib
    import pool_v2_route as m
    importlib.reload(m)
    m.use_set("b6")
    b6 = ROOT / "runs/builder/pool-v2-b6"
    assert m.OUT == b6 and m.GRID.parent == b6
    for s, p in m.SIDES.items():
        assert b6 in p.parents or p == b6, (s, p)
    importlib.reload(m)  # back to the default for other tests
    assert m.OUT == ROOT / "runs/builder/pool-v2-route"


def test_b6_list_check_write_nothing_old():
    before = snapshot()
    r = run("--set", "b6", "list")
    assert r.returncode == 0 and len(r.stdout.split()) == 6
    c = json.loads(run("--set", "b6", "check").stdout.strip().splitlines()[-1])
    assert c["n"] == 6 and c["sha_ok"] == 6
    assert snapshot() == before
