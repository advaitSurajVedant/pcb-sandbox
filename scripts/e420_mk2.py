"""make scripts/e420_ladder2.py (E420 s2) from e420_ladder.py: whole-board relay window, prune dangling vias after lift and lay"""
from pathlib import Path
R = Path(__file__).resolve().parents[1]
s = (R / "scripts/e420_ladder.py").read_text()


def rep(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)


rep('D = ROOT / "runs/builder/e420" / SHORT', 'D = ROOT / "runs/builder/e420/s2" / SHORT')
s = s.replace("D.parent / (TAGJ", "D.parent / ('s2_' + TAGJ")
rep("MARGIN = 8.0", "MARGIN = 8.0\nWHOLE = True")
rep("        cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1\n",
    "        cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1\n"
    "        if WHOLE:\n            cy0, cx0, cy1, cx1 = 0, 0, gr.H, gr.W\n")
rep('''def lift_local(srcf, tag, nets, line, r):''', '''def prune_vias(f, nets, line, r):
    """delete vias whose net has copper on fewer than 2 layers at the via (no through pad there); returns count"""
    bd = pcbnew.LoadBoard(str(f)); n = 0
    zn = {z.GetNetname() for z in bd.Zones()}
    again = True
    while again:
        again = False
        trk = list(bd.GetTracks()); pads = list(bd.GetPads())
        for v in [t for t in trk if t.GetClass() == "PCB_VIA" and t.GetNetname() in nets and near(t, line[0], line[1], r + 3)]:
            p = v.GetPosition(); nm = v.GetNetname(); ls = set(); thru = False
            for q in pads:
                if q.GetNetname() == nm and q.HitTest(p):
                    if q.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                        thru = True
                    ls.add(q.GetLayer())
            if thru or nm in zn:
                continue
            for t in trk:
                if t.GetClass() == "PCB_VIA" or t.GetNetname() != nm:
                    continue
                for e in (t.GetStart(), t.GetEnd()):
                    if abs(e.x - p.x) < 1000 and abs(e.y - p.y) < 1000:
                        ls.add(t.GetLayer())
            if len(ls) < 2:
                bd.RemoveNative(v); n += 1; again = True; break
    if n:
        pcbnew.SaveBoard(str(f), bd)
    return n


def lift_local(srcf, tag, nets, line, r):''')
rep("    pcbnew.SaveBoard(str(dst), bd); F._sidecars(BASE, dst)\n    return dst",
    "    pcbnew.SaveBoard(str(dst), bd); F._sidecars(BASE, dst)\n    prune_vias(dst, nets, line, r)\n    return dst")
rep("    MF.write(src, dst, laid); F._sidecars(BASE, dst); F.refill(dst)",
    "    MF.write(src, dst, laid); F._sidecars(BASE, dst); F.refill(dst)")
(R / "scripts/e420_ladder2.py").write_text(s)
