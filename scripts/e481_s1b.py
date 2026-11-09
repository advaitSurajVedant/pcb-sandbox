"""E481 s1b: look at the 39 DSN-vs-plan mismatches. Prints <=20 lines."""
import re, json, math, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
src = open(R/"scripts/e481_s1.py").read().split("def inter")[0]
exec(compile(src, "e481", "exec"))
dl = [w for w in dwires if keyw(*w) not in pk]
pl = [s for s in PS if keyw(tuple(s["a"]), tuple(s["b"]), s["layer"], s["net"]) not in dk]
print(len(dl), len(pl))
# nearest plan segment for each dsn-only: endpoint distance
res = []
for w in dl:
    best = None
    for s in pl:
        a, b = tuple(s["a"]), tuple(s["b"])
        d1 = max(math.dist(w[0], a), math.dist(w[1], b)); d2 = max(math.dist(w[0], b), math.dist(w[1], a))
        d = min(d1, d2)
        if best is None or d < best[0]: best = (d, s["layer"], w[2], s["net"][-4:], w[3][-4:])
    res.append(best)
ds = sorted(r[0] for r in res)
print("nearest max-endpoint dist mm: min %.4f med %.4f max %.3f" % (ds[0], ds[len(ds)//2], ds[-1]))
print("layer differs", sum(r[1] != r[2] for r in res), "net differs", sum(r[3] != r[4] for r in res))
print("n<0.01:", sum(d < .01 for d in ds), "n<0.2:", sum(d < .2 for d in ds))
for w in dl[:3]: print(w)
for s in pl[:3]: print(s["a"], s["b"], s["layer"], s["net"][-4:])
vp = [v for v in PV if (round(v["x"],3), round(v["y"],3)) not in dv]
vd = [(x, y) for x, y, n in dvias if (round(x,3), round(y,3)) not in pv]
print("vias plan-only", [(v["x"], v["y"]) for v in vp], "dsn-only", vd)
