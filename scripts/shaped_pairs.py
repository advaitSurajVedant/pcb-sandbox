"""system python: shaped_pairs.py <board with filled zones> <pairs.json [[net,x1,y1,x2,y2],...]>
For each pair: nearest pad of that net to each end (mm), and whether they share a filled-zone component (pads linked
through filled outlines of the net's zones). Prints one JSON line."""
import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
pairs = json.load(open(sys.argv[2]))
out = []
for net, x1, y1, x2, y2 in pairs:
    pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]
    par = list(range(len(pads)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != net:
            continue
        for lay in z.GetLayerSet().Seq():
            fp = z.GetFilledPolysList(lay)
            for o in range(fp.OutlineCount()):
                one = pcbnew.SHAPE_POLY_SET()
                one.AddOutline(fp.COutline(o))
                for k in range(fp.HoleCount(o)):
                    one.AddHole(fp.CHole(o, k))
                mem = [i for i, p in enumerate(pads) if p.IsOnLayer(lay) and one.Collide(p.GetPosition(), 10000)]
                for j in mem[1:]:
                    par[find(j)] = find(mem[0])

    def near(x, y):
        return min(range(len(pads)), key=lambda i: (pads[i].GetPosition().x / 1e6 - x) ** 2 + (pads[i].GetPosition().y / 1e6 - y) ** 2)

    a, c = near(x1, y1), near(x2, y2)
    nm = lambda i: pads[i].GetParentFootprint().GetReference() + "." + pads[i].GetNumber()  # noqa: E731
    out.append({"net": net, "a": nm(a), "b": nm(c), "joined": find(a) == find(c)})
print(json.dumps({"k": sum(o["joined"] for o in out), "pairs": out}))
