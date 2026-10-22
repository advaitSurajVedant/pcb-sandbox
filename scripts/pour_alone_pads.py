"""system python: argv cur(board with filled pours) pad-ids-json [["U1","8"],...]. Union pads of a net through filled
zone outlines (same layer, same outline) and through-hole pads (link layers). Prints per net the component sizes and
the component index of each listed pad."""
import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
want = json.loads(sys.argv[2])
nets = sorted({p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() in ("GND", "+3V3")})
res = {}
for net in nets:
    pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]
    par = list(range(len(pads)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    keys = {}
    for i, p in enumerate(pads):
        for z in b.Zones():
            if z.GetIsRuleArea() or z.GetNetname() != net:
                continue
            for lay in z.GetLayerSet().Seq():
                if not p.IsOnLayer(lay):
                    continue
                fp = z.GetFilledPolysList(lay)
                for o in range(fp.OutlineCount()):
                    one = pcbnew.SHAPE_POLY_SET()
                    one.AddOutline(fp.COutline(o))
                    for k in range(fp.HoleCount(o)):
                        one.AddHole(fp.CHole(o, k))
                    if one.Collide(p.GetPosition(), 10000):
                        keys.setdefault((id(z), lay, o), []).append(i)
    for v in keys.values():
        for j in v[1:]:
            par[find(j)] = find(v[0])
    # through-hole pads in two different fills of the same net are the same copper only via the pad itself: handled
    # because the same pad index appears in both keys lists.
    comp = {}
    for i in range(len(pads)):
        comp.setdefault(find(i), []).append(i)
    sizes = sorted((len(v) for v in comp.values()), reverse=True)
    big = max(comp, key=lambda r: len(comp[r]))
    info = {}
    for ref, num in want:
        for i, p in enumerate(pads):
            if p.GetParentFootprint().GetReference() == ref and p.GetNumber() == num:
                info[f"{ref}.{num}"] = "big" if find(i) == big else "other"
    res[net] = {"pads": len(pads), "top_sizes": sizes[:6], "wanted": info}
print(json.dumps(res))
