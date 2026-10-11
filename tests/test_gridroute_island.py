"""pcb-x0cy item 1: scripts/gridroute_island.py comp() returns the whole island on pcb-r6xi's RX5808
pre-fallback board; the stock comp() returns the item alone (its call raises TypeError)."""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "runs/builder/route-repeat/dbg"
PRE = D / "pre.kicad_pcb"
pytestmark = pytest.mark.skipif(not PRE.exists(), reason="pcb-r6xi pre-fallback board not stored")

PROBE = """
import sys, json, re
src = open(sys.argv[1]).read()
src = src.replace("    ca, cb = comp(A), comp(B)\\n", "    ca, cb = comp(A), comp(B)\\n    print('SETS', json.dumps([sorted(ca), sorted(cb)]), file=sys.stderr)\\n", 1)
sys.argv = [sys.argv[1]] + sys.argv[2:]
exec(compile(src, "gr", "exec"), {"__name__": "__main__", "__file__": sys.argv[0]})
"""


def sets(script, ua, ub, c):
    p = subprocess.run(["/usr/bin/python3", "-c", PROBE, str(script), str(PRE), str(D / "t_out.kicad_pcb"), c["net"], ua, ub,
                        "0.15", "0.0", "0.5", "40"], capture_output=True, text=True)
    line = [x for x in p.stderr.splitlines() if x.startswith("SETS")]
    assert line, p.stderr[-400:]
    a, b = json.loads(line[-1][5:])
    return set(a), set(b)


def uuid_with_prefix(pfx):
    import re
    txt = PRE.read_text()
    m = re.findall(r"\(uuid \"?(" + pfx + r"[0-9a-f-]+)\"?\)", txt)
    assert m, pfx
    return m[0]


def test_island_variant_returns_whole_island():
    c = json.loads((D / "conn.json").read_text())
    ua = c["ua"]
    far_long = uuid_with_prefix("afd7")   # the 2.18 mm GNDA track
    far_short = uuid_with_prefix("ff33")  # the 0.68 mm GNDA track
    stock_a, stock_b = sets(ROOT / "router/fr_keepout/gridroute.py", ua, far_short, c)
    assert len(stock_b) == 1
    va, vb_short = sets(ROOT / "scripts/gridroute_island.py", ua, far_short, c)
    _, vb_long = sets(ROOT / "scripts/gridroute_island.py", ua, far_long, c)
    assert len(vb_short) > 1
    assert vb_short == vb_long
    assert far_short in vb_short and far_long in vb_short
