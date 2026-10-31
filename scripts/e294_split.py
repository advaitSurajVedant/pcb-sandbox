"""E294 step 1 part A: split srambo stage-08 unconnected by lane class (informational).
usage: e294_split.py -> runs/builder/e294/s1.md"""
import json, math, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402

W = ROOT / "runs/builder/e291/full/srambo/all"
O = ROOT / "runs/builder/e294"
O.mkdir(parents=True, exist_ok=True)
f = W / "stages/08-fr-ripup.kicad_pcb"
dj = O / "drc08.json"
if not dj.exists():
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj), str(f)], capture_output=True)
j = json.loads(dj.read_text())
un = j.get("unconnected_items", [])
lanes = json.load(open(W / "fr-work/lanes.json"))
tree = sexpr.parse_file(f)
nm = geom.netmap(tree)
# net name -> lane segs
lane_nets = {}
for l in lanes:
    p = l["pts"]
    for i in range(len(p) - 1):
        lane_nets.setdefault(l["net"], []).append((l["layer"], p[i], p[i + 1]))
print("lane net keys sample", list(lane_nets)[:3], file=sys.stderr)


def dseg(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / L2))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


rows, cls = [], {1: 0, 2: 0, 3: 0}
for u in un:
    its = u.get("items", [])
    if len(its) < 2:
        continue
    m = re.search(r"\[(.*?)\]", its[0].get("description", ""))
    net = m.group(1) if m else "?"
    P = [(i["pos"]["x"], i["pos"]["y"]) for i in its[:2]]
    mid = ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2)
    key = None
    for k in lane_nets:
        if str(k) == net or str(k).strip("/") == net.strip("/"):
            key = k
    laned = key is not None
    near = [min(dseg(p[0], p[1], a, b) for _, a, b in lane_nets[key]) for p in P] if laned else []
    # lane island: a lane end is within 0.3 mm of an unconnected endpoint? class 1 if either endpoint is far from lane (>0.3) is "gap between pad and lane"
    if laned:
        c = 1 if max(near) < 1.0 or min(near) < 0.3 else 2
    else:
        # lane segs crossed by the ratsnest line
        c = 3
    cls[c] += 1
    cross = 0
    for k, segs in lane_nets.items():
        if k == key:
            continue
        for _, a, b in segs:
            if dseg(mid[0], mid[1], a, b) < 0.3:
                cross += 1
    rows.append((net, c, round(math.dist(*P), 2), [round(x, 2) for x in near], cross))
md = ["# E294 s1 part A srambo stage-08 opens by class (informational)", "", "total %d; class1 (laned, a lane near an end) %d; class2 (laned, other) %d; class3 (no lane) %d" % (len(rows), cls[1], cls[2], cls[3]),
      "", "| net | class | gap mm | end-to-lane mm | lane segs near ratsnest mid |", "|---|---|---|---|---|"]
md += ["| %s | %d | %s | %s | %d |" % r for r in rows]
(O / "s1.md").write_text("\n".join(md) + "\n")
print("\n".join(md[2:3]))
