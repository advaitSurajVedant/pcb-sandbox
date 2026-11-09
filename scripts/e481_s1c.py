"""E481 s1c: crossings among plan/fix copper themselves and vs other-net copper (distance-based). <=20 lines."""
import re, json, math, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
src = open(R/"scripts/e481_s1.py").read().split("txt = open")[0]
exec(compile(src, "e481", "exec"))
def inter(a, b_, c, d):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return o(a, b_, c)*o(a, b_, d) < 0 and o(c, d, a)*o(c, d, b_) < 0
def pds(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.dist(p, (a[0]+t*dx, a[1]+t*dy))
def sd(s, t):
    if inter(s[0], s[1], t[0], t[1]): return 0.0
    return min(pds(s[0], t[0], t[1]), pds(s[1], t[0], t[1]), pds(t[0], s[0], s[1]), pds(t[1], s[0], s[1]))
# fix vs fix, different net, same layer
ff = [(i, j) for i in range(len(dwires)) for j in range(i+1, len(dwires)) if dwires[i][2] == dwires[j][2] and dwires[i][3] != dwires[j][3] and inter(dwires[i][0], dwires[i][1], dwires[j][0], dwires[j][1])]
print("fix-fix different-net true crossings:", len(ff))
# import-board tracks of bus nets that are NOT in dsn (the 13 extras)
extra = [t for t in bus if keyw(*t) not in dk]
print("import bus tracks not in dsn:", len(extra), "nets", sorted({t[3][-4:] for t in extra}))
# those that cross fix wires of another net, or other-net import tracks
nonbus = [t for t in tr if not t[3].endswith(BUS)]
xe = sum(1 for t in extra if any(w[2] == t[2] and w[3] != t[3] and inter(t[0], t[1], w[0], w[1]) for w in dwires))
print("extras crossing a different-net fix wire:", xe)
# non-bus import tracks within 0.1mm (overlap) of fix wires, per layer
near = [(t, w) for t in nonbus for w in dwires if t[2] == w[2] and sd(t, w) < 0.1]
print("non-bus import tracks within 0.1mm of a fix wire:", len({(t[0], t[1]) for t, w in near}))
bb = [(t, s) for t in bus for s in bus if t[2] == s[2] and t[3] != s[3] and inter(t[0], t[1], s[0], s[1])]
print("bus-vs-bus other-net crossings in import:", len(bb) // 2)
# are the extras same coords as plan, shifted? segments of a split plan wire
pl_pts = {p for s in PS for p in (tuple(round(x, 3) for x in s["a"]), tuple(round(x, 3) for x in s["b"]))}
print("extras with both endpoints on plan vertices:", sum(1 for t in extra if all(tuple(round(x, 3) for x in p) in pl_pts for p in t[:2])))
