"""E121: one reason for every unlaid bus net of the 59 (arm 3's bus pass). Foreground, about 90 s.
usage: /usr/bin/python3 scripts/e121_reasons.py -> runs/builder/e121/reasons.json"""
import collections, json, os, sys
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox")
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0"
des = ROOT / "runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb"
O = ROOT / "runs/builder/e121/bus2"; O.mkdir(parents=True, exist_ok=True)
os.environ.update(PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT="16", PCB_E119="1", PCB_E121="1", PCB_E119_DES=str(des))
from router.bundle_core import core, reach, __main__ as bm
cap = {}
orig = reach.yield_walls


def yw(d, rb, lanes, vias, via_owner, conns, max_s=60.0):
    cap["lanes_before"] = {ln["conn"] for ln in lanes}
    g = orig(d, rb, lanes, vias, via_owner, conns, max_s)
    cap["gone"] = set(g)
    cap["d_conns"] = [(c["id"], c["net"]) for c in d["conns"]]
    cap["lanes_after"] = {ln["conn"] for ln in lanes}
    return g


core.reach.yield_walls = yw
for ext in (".kicad_pro", ".kicad_dru"):
    p = src / ("input" + ext)
    if p.is_file():
        (O / ("core" + ext)).write_bytes(p.read_bytes())
bm.main(["x", str(src / "input.kicad_pcb"), str(O / "core.kicad_pcb"), "150", "0", "--core-only"])
cap_rows = json.load(open(ROOT / "runs/builder/e113/cap.json"))["rows"]
s59 = sorted(n for n, v in cap_rows.items() if v["in59"])
by_net = collections.defaultdict(list)
for cid, net in cap["d_conns"]:
    by_net[net].append(cid)
rows = {}
for n in s59:
    cs = by_net.get(n, [])
    if not cs:
        rows[n] = "not_in_bus_input"
        continue
    kept = [c for c in cs if c in cap["lanes_after"]]
    gone = [c for c in cs if c in cap["gone"]]
    if len(kept) == len(cs):
        rows[n] = "laid"
    elif gone:
        rows[n] = "walls_off"
    elif cap["lanes_before"] and not any(c in cap["lanes_before"] for c in cs):
        rows[n] = "no_path_on_layer"
    else:
        rows[n] = "other"
cnt = collections.Counter(rows.values())
json.dump({"counts": dict(cnt), "rows": rows}, open(ROOT / "runs/builder/e121/reasons.json", "w"), indent=1)
print(dict(cnt))
