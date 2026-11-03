import pcbnew, collections, math, re, json
b = pcbnew.LoadBoard("runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb")
mm = lambda v: v / 1e6
wd = collections.Counter()
trs = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
for t in trs:
    if re.search(r"/D\d+$", t.GetNetname()):
        wd[round(mm(t.GetWidth()), 3)] += 1


def o(P, Q, R):
    return (Q.x - P.x) * (R.y - P.y) - (Q.y - P.y) * (R.x - P.x)


gaps = collections.Counter()
for fp in b.GetFootprints():
    ps = list(fp.Pads())
    for i, p in enumerate(ps):
        for q in ps[i + 1:]:
            a, c = p.GetPosition(), q.GetPosition()
            if abs(math.hypot(mm(a.x - c.x), mm(a.y - c.y)) - 2.54) > 0.01:
                continue
            for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
                n = 0
                for t in trs:
                    if t.GetLayer() != lay:
                        continue
                    s, e = t.GetStart(), t.GetEnd()
                    if o(a, c, s) * o(a, c, e) < 0 and o(s, e, a) * o(s, e, c) < 0:
                        n += 1
                gaps[(lay, n)] += 1
print(json.dumps(dict(width_D_nets=dict(wd), gap_counts=dict((str(k[0]) + ":" + str(k[1]), v) for k, v in gaps.items()))))
