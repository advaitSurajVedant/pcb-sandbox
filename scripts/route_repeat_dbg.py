"""pcb-r6xi: run a debug copy of gridroute.py (hashes of its grids, to stderr) N times on the pre_fallback board of rx1.
No router code is edited: the copy lives in runs/builder/route-repeat/dbg/. usage: route_repeat_dbg.py <seed|random> <n> [rx]"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder/route-repeat"
src = (ROOT / "router/fr_keepout/gridroute.py").read_text()
hook = ("    import hashlib as _h\n    _hs = lambda a: _h.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:8]\n"
        "    print('DBG', 'items', len(items), 'ca', len(ca), 'cb', len(cb), 'blk', [_hs(b) for b in blk], 'vblk', _hs(vblk),\n"
        "          'goal', [_hs(g) for g in goal], 'start', [_hs(g) for g in start], file=sys.stderr)\n")
assert "    # A*\n    cap = W * H\n" in src
src = src.replace("    # A*\n    cap = W * H\n", hook + "    # A*\n    cap = W * H\n", 1)
dbg = B / "dbg"
dbg.mkdir(exist_ok=True)
(dbg / "gridroute_dbg.py").write_text(src)
seed, n = sys.argv[1], int(sys.argv[2])
rx = sys.argv[3] if len(sys.argv) > 3 else "rx1"
pre = B / rx / "keep/pre_fallback.kicad_pcb"
(dbg / "pre.kicad_pcb").write_bytes(pre.read_bytes())
(dbg / "pre.kicad_pro").write_bytes(pre.with_suffix(".kicad_pro").read_bytes())
# the connection fallback tried: take it from the stored DRC of the first isolated run (net + two item uuids)
conn = json.loads((B / "dbg/conn.json").read_text())
if len(sys.argv) > 4 and sys.argv[4] == "swap":
    conn["ua"], conn["ub"] = conn["ub"], conn["ua"]
env = dict(os.environ)
env.pop("PYTHONHASHSEED", None)
if seed != "random":
    env["PYTHONHASHSEED"] = seed
for k in range(n):
    p = subprocess.run(["/usr/bin/python3", str(dbg / "gridroute_dbg.py"), str(dbg / "pre.kicad_pcb"), str(dbg / f"o{k}.kicad_pcb"),
                        conn["net"], conn["ua"], conn["ub"], "0.15", "0.0", "0.5", "40"], env=env, capture_output=True, text=True)
    d = [x for x in p.stderr.splitlines() if x.startswith("DBG")]
    o = [x for x in p.stdout.splitlines() if x.startswith("{")]
    j = json.loads(o[-1]) if o else {}
    print(k, j.get("expanded"), (d[-1][4:] if d else p.stderr[-100:])[:150])
