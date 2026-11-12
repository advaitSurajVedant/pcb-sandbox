import sys
bi = int(sys.argv[1])
sys.argv = [sys.argv[0]]
sys.path.insert(0, "scripts")
import e516_lay as L
import numpy as np
from collections import deque

nid = {nm: i for i, nm in enumerate(L.B["nets"])}
b = L.bun[bi]
n = b["wires"]
pn = [nid.get(nm, -1) for nm in b["nets"]]
ea, eb = b["ends_a"], b["ends_b"]
fw, vw = (n - 1) * L.PITCH + L.W, (n - 1) * L.VPITCH + L.VIA
mt, mv = L.build_masks(fw, vw, dict(tracks=[], vias=[]))
fas = L.fan_for(ea, b["nets"], pn, L.B["pads"], np.mean(eb, 0), [0, 1], None, mt)
fbs = L.fan_for(eb, b["nets"], pn, L.B["pads"], np.mean(ea, 0), [0, 1], None, mt)
print("A fans", [(f["nrm"], f["layer"], f["F"], f["S"], f["cell"]) for f in fas])
print("B fans", [(f["nrm"], f["layer"], f["F"], f["S"], f["cell"]) for f in fbs])
mvb = mv[0] | mv[1]
for fa in fas:
    seen = set()
    st = (fa["layer"], *fa["cell"])
    seen.add(st)
    dq = deque([st])
    while dq:
        l, i, j = dq.popleft()
        nb = [(l, i + dx, j + dy) for dx, dy in L.DIRS]
        if not mvb[j, i] and not mt[1 - l][j, i]:
            nb.append((1 - l, i, j))
        for q in nb:
            if 0 <= q[1] < L.NX and 0 <= q[2] < L.NY and q not in seen and not mt[q[0]][q[2], q[1]]:
                seen.add(q)
                dq.append(q)
    best = []
    for fb in fbs:
        g = fb["cell"]
        best.append((min(abs(i - g[0]) + abs(j - g[1]) for l, i, j in seen), fb["nrm"]))
    xs = [L.xy(i, j) for l, i, j in seen]
    print("from A", fa["nrm"], "reached", len(seen), "x", round(min(x for x, y in xs)), round(max(x for x, y in xs)),
          "y", round(min(y for x, y in xs)), round(max(y for x, y in xs)), "dist to B fans", best)
