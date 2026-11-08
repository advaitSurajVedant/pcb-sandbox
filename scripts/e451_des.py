"""E451 s1 designer part, offline from rows.json: designer tracks near each failed bend's gap mid T, true clearance to other-net pads."""
import sys; sys.path.insert(0, ".")
import json, math, collections
import numpy as np, pcbnew
from router.fr_keepout import lane_ribbon_lay as LR
d = json.load(open('runs/builder/e451/rows.json'))
b = pcbnew.LoadBoard('runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb')
mm = lambda v: v / 1e6
trk = [(mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), t.GetLayerName(), mm(t.GetWidth()), t.GetNetname()) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
pads = [(p, mm(p.GetBoundingBox().GetLeft()) - 1, mm(p.GetBoundingBox().GetTop()) - 1, mm(p.GetBoundingBox().GetRight()) + 1, mm(p.GetBoundingBox().GetBottom()) + 1) for f in b.GetFootprints() for p in f.Pads()]
def sd(t, pd, ly):
    n = max(2, int(math.dist(t[:2], t[2:4]) / 0.02))
    pts = np.array([(t[0] + (t[2] - t[0]) * i / n, t[1] + (t[3] - t[1]) * i / n) for i in range(n + 1)])
    return float(LR._poly_dist(LR._padpoly(pd, ly), pts).min())
rows = []
for r in d['bends']:
    T = r['tri'][1]; ly = r['layer']; L = pcbnew.F_Cu if ly == 'F.Cu' else pcbnew.B_Cu
    near = [t for t in trk if t[4] == ly and min(math.dist(T, (t[0] + (t[2] - t[0]) * s / 20, t[1] + (t[3] - t[1]) * s / 20)) for s in range(21)) < 1.5]
    best = None
    for t in near:
        for p, x0, y0, x1, y1 in pads:
            if p.GetNetname() == t[6] or not p.IsOnLayer(L) or max(t[0], t[2]) < x0 or min(t[0], t[2]) > x1 or max(t[1], t[3]) < y0 or min(t[1], t[3]) > y1:
                continue
            c = sd(t, p, L) - t[5] / 2
            if best is None or c < best[0]:
                best = (c, t[6], p.GetParentFootprint().GetReference() + p.GetNumber())
    rows.append(None if best is None else dict(clear=round(best[0], 3), net=best[1], pad=best[2], ok=best[0] >= d['c'] - 0.005))
ds = [x for x in rows if x]
print('bends', len(rows), 'with designer copper within 1.5mm', len(ds), 'designer clear>=0.2:', sum(x['ok'] for x in ds), 'min clears', sorted(x['clear'] for x in ds)[:8])
json.dump(rows, open('runs/builder/e451/designer.json', 'w'))
