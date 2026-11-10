p = 'scripts/e498_mkplan.py'
s = open(p).read()
a = s.index("def plan_D")
b = s.index("def seed_board")
new = '''def plan_D():
    """Designer's real copper (raw board) for the 60 nets: every track segment and via, his layer and spot."""
    d = pcbnew.LoadBoard(str(ROOT / "runs/fixtures/kitspace_120-channel-test-board/raw.kicad_pcb"))
    nets = {r["net"] for r in B}
    segs, vias = [], []
    for t in d.GetTracks():
        n = t.GetNetname()
        if n not in nets:
            continue
        if t.GetClass() == "PCB_VIA":
            vias.append(dict(net=n, x=round(mm(t.GetPosition().x), 3), y=round(mm(t.GetPosition().y), 3), dia=round(mm(t.GetWidth()), 3), drill=round(mm(t.GetDrillValue()), 3), type="protect"))
        elif t.GetClass() == "PCB_TRACK":
            segs.append(dict(net=n, layer=d.GetLayerName(t.GetLayer()), w=round(mm(t.GetWidth()), 3), a=[mm(t.GetStart().x), mm(t.GetStart().y)], b=[mm(t.GetEnd().x), mm(t.GetEnd().y)], type="protect"))
        else:
            print("skipped", t.GetClass(), n)
    return segs, vias


def plan_R():
    """All 60 links on B.Cu, a via at each end. Links of a row whose spans overlap get lanes 0, +0.6, -0.6 mm (start order);
    lane 0: via in the pad when it fits (else 0.6 beside); lanes +-0.6: via beside the pad with an F.Cu stub."""
    segs, vias, moved = [], [], 0
    rows = {}
    for r in B:
        rows.setdefault(round(r["pads"][0][1], 2), []).append(r)
    for y, lst in rows.items():
        lst.sort(key=lambda r: min(r["pads"][0][0], r["pads"][1][0]))
        cl = []
        for r in lst:
            lo, hi = sorted((r["pads"][0][0], r["pads"][1][0]))
            if cl and lo < cl[-1][0]:
                cl[-1][0] = max(cl[-1][0], hi); cl[-1][1].append(r)
            else:
                cl.append([hi, [r]])
        for _, members in cl:
            for k, r in enumerate(members):
                lane = (0, 0.6, -0.6)[k % 3]
                n, pa = r["net"], r["pads"]
                pts = []
                for i in (0, 1):
                    x, yy = pa[i]
                    if lane == 0 and via_gap(n, x, yy) >= 0:
                        pts.append((x, yy, False))
                    else:
                        if lane == 0:
                            moved += 1
                        pts.append((x, yy + (lane or 0.6), True))
                for x, yy, off in pts:
                    vias.append(dict(net=n, x=round(x, 3), y=round(yy, 3), dia=VD, drill=VDR, type="protect"))
                segs.append(dict(net=n, layer="B.Cu", w=W, a=[pts[0][0], pts[0][1]], b=[pts[1][0], pts[1][1]], type="protect"))
                for i in (0, 1):
                    if pts[i][2]:
                        segs.append(dict(net=n, layer="F.Cu", w=W, a=list(pa[i]), b=[pts[i][0], pts[i][1]], type="protect"))
    return segs, vias, moved


'''
s = s[:a] + new + s[b:]
s = s.replace("t.SetWidth(pcbnew.FromMM(VD)); t.SetDrill(pcbnew.FromMM(VDR))", "t.SetWidth(pcbnew.FromMM(v['dia'])); t.SetDrill(pcbnew.FromMM(v['drill']))")
open(p, 'w').write(s)
