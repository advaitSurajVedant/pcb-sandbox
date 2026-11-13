"""E530: karabas notrunk opens (E526 s0-notrunk) vs v40 opens (e14 c1..c3), by net. Appends to runs/builder/e530/trunk_boards.md."""
import json, sys, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
w = ROOT / "runs/builder/e526/job/work/s0-notrunk"
r = m.autopsy(str(w / "routed.kicad_pcb"), str(w / "bare.kicad_pcb"), None)
print([k for k in r if k != "classes"][:12])
def nets(o):
    out = []
    for c in o.get("list") or []:
        out.append((c.get("net"), c.get("cause") or c.get("class")))
    return out
mine = nets(r)
sets = []
for c in (1, 2):
    f = ROOT / ("runs/autopsy/fr-keepout@v40-e14-c%d/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json" % c)
    d = json.loads(f.read_text())
    sets.append(nets(d))
print("notrunk", len(mine), sorted(mine)[:12])
for i, s in enumerate(sets, 1):
    a = {n for n, _ in mine}; b = {n for n, _ in s}
    print("v40 c%d" % i, len(s), "same nets", len(a & b), "only notrunk", sorted(a - b), "only v40", sorted(b - a))
