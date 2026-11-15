"""E547: does every seeded segment/via of the locked nets exist (same net, layer, endpoints within 5 um, either order, or lying on
a longer collinear segment) in the routed board? usage: /usr/bin/python3 scripts/e547_geom.py <seeded> <routed> -> JSON."""
import json, sys
from pathlib import Path
import pcbnew
NETS = set(json.load(open(Path(__file__).resolve().parent.parent / "runs/builder/e547/nets.json"))["nets"])
TOL = 5000


def items(f):
    b = pcbnew.LoadBoard(f)
    segs, vias = [], []
    for x in b.GetTracks():
        n = x.GetNetname()
        if n not in NETS:
            continue
        if x.Type() == pcbnew.PCB_VIA_T:
            p = x.GetPosition()
            vias.append((n, p.x, p.y))
        else:
            a, c = x.GetStart(), x.GetEnd()
            segs.append((n, x.GetLayer(), a.x, a.y, c.x, c.y))
    return segs, vias


def on(px, py, s):
    n, l, ax, ay, bx, by = s
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return abs(px - ax) <= TOL and abs(py - ay) <= TOL
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2 <= TOL * TOL


s0, v0 = items(sys.argv[1])
s1, v1 = items(sys.argv[2])
lost = 0
bynet = {}
for s in s0:
    ok = any(r[0] == s[0] and r[1] == s[1] and on(s[2], s[3], r) and on(s[4], s[5], r) for r in s1)
    bynet.setdefault(s[0], [0, 0])[0 if ok else 1] += 1
    lost += not ok
vl = 0
for v in v0:
    ok = any(w[0] == v[0] and abs(w[1] - v[1]) <= TOL and abs(w[2] - v[2]) <= TOL for w in v1)
    vl += not ok
print(json.dumps(dict(seeded_segs=len(s0), routed_segs_on_nets=len(s1), segs_lost=lost, seeded_vias=len(v0), routed_vias=len(v1), vias_lost=vl,
                      per_net_kept_lost=bynet)))
