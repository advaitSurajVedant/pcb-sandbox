import sys, json
sys.path.insert(0, ".")
exec(open("scripts/e066_try.py").read().split("for net, ia, ib in cs:")[0])
net, ia, ib = cs[0]
A = resolve(ia, (ib["pos"]["x"], ib["pos"]["y"])); Bq = resolve(ib, (ia["pos"]["x"], ia["pos"]["y"]))
print(A, Bq, m.w, m.c, m.cell)
for P in (A, Bq):
    x, y = int((P[0]-m.x0)/m.cell), int((P[1]-m.y0)/m.cell)
    print(P, "hard", m.hard[:, x-2:x+3, y-2:y+3].sum(axis=(1,2)).tolist(), "own-hard cell", m.hard[P[2], x, y])
nc = b.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(net)
print(nc.GetName(), nc.GetTrackWidth()/1e6, nc.GetClearance()/1e6)
