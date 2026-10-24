import sys, json
sys.path.insert(0, ".")
sys.argv = ["x", "Horticulture", "0.35", "0.04"]
exec(open("scripts/e066_try.py").read().split("for net, ia, ib in cs:")[0])
net, ia, ib = cs[0]
A = resolve(ia, (ib["pos"]["x"], ib["pos"]["y"])); Bq = resolve(ib, (ia["pos"]["x"], ia["pos"]["y"]))
r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
print(A, Bq, r["reach"], len(r["path"]))
cell = m.cell
cross = [(round(x,2), round(y,2), l) for x, y, l in r["path"] if m.soft[l, int((x-m.x0)/cell), int((y-m.y0)/cell)] > 0]
print("crossing cells", len(cross), cross[:4], cross[-2:])
for u in r["members"]:
    for t in b.GetTracks():
        if t.m_Uuid.AsString() == u:
            print(t.GetNetname(), t.GetLayerName(), t.GetStart().x/1e6, t.GetStart().y/1e6, t.GetEnd().x/1e6, t.GetEnd().y/1e6, t.GetWidth()/1e6)
