"""E188 helper (kicad python): uuid of the pad of a net nearest to each given point. argv: board, in.json (list of [net, [x,y]]), out.json."""
import json, sys
import pcbnew
MM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
pads = list(b.GetPads())
res = []
for net, (x, y) in json.load(open(sys.argv[2])):
    best = None
    for p in pads:
        if p.GetNetname() != net:
            continue
        q = p.GetPosition()
        d = max(abs(q.x / MM - x), abs(q.y / MM - y))
        if best is None or d < best[0]:
            best = (d, p.m_Uuid.AsString())
    res.append([best[1], best[0]] if best else [None, None])
json.dump(res, open(sys.argv[3], "w"))
