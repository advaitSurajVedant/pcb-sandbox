"""E582 step 2: per walled open, the pad at each end, its pitch to the nearest other-net pad, v 0.5 + 2*clearance."""
import json, math
from pathlib import Path
import pcbnew
B = pcbnew.LoadBoard("runs/e580/out/r1/newer-motor-controllers_stm32f407riser/placed.kicad_pcb")
W = json.load(open("runs/e582/walls.json"))
MM = 1e6
pads = [p for fp in B.GetFootprints() for p in fp.Pads()]
CLR, WID = 0.15, 0.5   # autopsy rules (ours); board's own class clearance is 0.2
rows = []

def near(pt):
    best = None
    for p in pads:
        c = p.GetPosition()
        d = math.hypot(c.x / MM - pt[0], c.y / MM - pt[1])
        if d < 0.6 and (best is None or d < best[0]):
            best = (d, p)
    return best[1] if best else None

def gap(p):
    g = 9.0
    pb = p.GetBoundingBox()
    for q in pads:
        if q is p or q.GetNetname() == p.GetNetname():
            continue
        qb = q.GetBoundingBox()
        dx = max(qb.GetLeft() - pb.GetRight(), pb.GetLeft() - qb.GetRight(), 0) / MM
        dy = max(qb.GetTop() - pb.GetBottom(), pb.GetTop() - qb.GetBottom(), 0) / MM
        g = min(g, math.hypot(dx, dy))
    return g

need = WID + 2 * CLR
for w in W:
    for end in ("a", "b"):
        p = near(w[end])
        if p is None:
            rows.append({"net": w["net"], "end": end, "ref": None})
            continue
        # a pad escape needs room for one trace between neighbours: gap between pad edges >= need? use bbox gap
        rows.append({"net": w["net"], "end": end, "ref": p.GetParentFootprint().GetReference(), "pad": p.GetNumber(),
                     "gap": round(gap(p), 3), "tight": gap(p) < need})
Path("runs/e582/gaps.json").write_text(json.dumps(rows, indent=1))
have = [r for r in rows if r.get("ref")]
byref = {}
for r in have:
    byref.setdefault(r["ref"], [0, 0])
    byref[r["ref"]][0] += 1
    byref[r["ref"]][1] += r["tight"]
print(json.dumps({"ends": len(rows), "found": len(have), "tight(<%.2f)" % need: sum(r["tight"] for r in have),
                  "by_ref(n,tight)": byref}))
