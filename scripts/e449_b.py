"""E449 (b): for the 120-channel stage-1 unrouted in-block pairs, pad geometry + gaps."""
import re, sys, json, math, collections
import pcbnew

W = "/home/advait/pcb-sandbox/runs/builder/e439/c1/work/bf-kitspace_120-channel-test-board/"
log = open(W + "fr-work/freerouting-stage1.log").read()
# unrouted pairs from the last listing block
pairs = re.findall(r"^\s+- (\S+)\s+->\s+(\S+)\s*$", log, re.M)
unr = set()
for a, b in pairs:
    unr.add(frozenset((a, b)))
brd = pcbnew.LoadBoard(W + "input.kicad_pcb")
mm = pcbnew.ToMM
pads = {}
for fp in brd.GetFootprints():
    for p in fp.Pads():
        pads[f"{fp.GetReference()}-{p.GetNumber()}"] = p


def dist(p, q):
    a, b = p.GetPosition(), q.GetPosition()
    return math.hypot(mm(a.x - b.x), mm(a.y - b.y))


rows = []
for pr in unr:
    a, b = sorted(pr)
    if a not in pads or b not in pads:
        rows.append((a, b, "missing"))
        continue
    pa, pb = pads[a], pads[b]
    d = dist(pa,pb)
    # nearest other-net pad gap (centre dist minus half-sizes) for pa
    best = 9e9
    for k, q in pads.items():
        if q.GetNetCode() == pa.GetNetCode() or q is pa:
            continue
        sz = max(mm(q.GetSizeX()), mm(q.GetSizeY())) / 2 + max(mm(pa.GetSizeX()), mm(pa.GetSizeY())) / 2
        g = dist(pa,q) - sz
        best = min(best, g)
    rows.append((a, b, round(d, 2), round(best, 3), pa.GetLayerSet().Seq()[:2] and str(pa.GetAttribute())))
print(len(pairs), len(unr), "missing", sum(r[2] == "missing" for r in rows))
ds = sorted(r[2] for r in rows if r[2] != "missing")
gs = sorted(r[3] for r in rows if r[2] != "missing")
print("dist min/med/max", ds[0], ds[len(ds) // 2], ds[-1])
print("nearest foreign pad gap min/med/max", gs[0], gs[len(gs) // 2], gs[-1])
print("gap<0.264+0.178:", sum(g < 0.264 for g in gs), "of", len(gs))
json.dump(rows, open("/home/advait/pcb-sandbox/runs/builder/e449/b_rows.json", "w"))
for r in rows[:3]:
    print(r)
