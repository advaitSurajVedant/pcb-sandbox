"""Debug for e469_s3: run it, then list own clashes for failing pins (piece index kinds). Run after exec of s3 in same process."""
import runpy, sys, collections
g = runpy.run_path("scripts/e469_s3.py")
pieces, connidx, bad, why = g["pieces"], g["connidx"], g["bad"], g["why"]
sdist, CLR, TOL, TW = g["sdist"], g["CLR"], g["TOL"], g["TW"]
kinds = collections.Counter()
ex = {}
for i, (pin, n, l, a, b, w) in enumerate(pieces):
    for j, (pin2, n2, l2, e, f, w2) in enumerate(pieces):
        if j != i and n2 != n and l2 == l and sdist(a, b, e, f) - w / 2 - w2 / 2 < CLR - TOL:
            k = (("C" if i in connidx else "F") + ("C" if j in connidx else "F"), pin[0] == pin2[0])
            kinds[k] += 1
            ex.setdefault(k, (pin, pin2, l, [round(x, 2) for x in a], [round(x, 2) for x in b], [round(x, 2) for x in e], [round(x, 2) for x in f]))
print(dict(kinds))
for k, v in list(ex.items())[:4]: print(k, v)
new, vias, pad_hit_pt, via_pad_hit, VD = g["new"], g["vias"], g["pad_hit_pt"], g["via_pad_hit"], g["VD"]
from collections import Counter
fb = set()
for i, (pin, n, l, a, b, w) in enumerate(pieces):
    if i in connidx: continue
    if pad_hit_pt(n, l, a, b, w): fb.add(pin)
    for (n2, l2, e, f, w2) in new:
        if n2 != n and l2 == l and sdist(a, b, e, f) - w / 2 - w2 / 2 < CLR - TOL: fb.add(pin)
    for j, (pin2, n2, l2, e, f, w2) in enumerate(pieces):
        if j not in connidx and j != i and n2 != n and l2 == l and sdist(a, b, e, f) - w / 2 - w2 / 2 < CLR - TOL: fb.add(pin)
for (pin, n, p) in vias:
    if via_pad_hit(n, p, VD): fb.add(pin)
fan_fit = Counter()
for r in g["table"]: fan_fit[r[3]] += (r[0], r[1]) not in fb
print("fan_only_fit", dict(fan_fit), "fan_bad_by_part", dict(Counter(p[0] for p in fb)))
