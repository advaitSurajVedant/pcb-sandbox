from pathlib import Path
p = Path("scripts/gridroute_x.py")
s = p.read_text()
s = s.replace("import json\nimport math\nimport sys\n", "import json\nimport math\nimport os\nimport sys\n", 1)
s = s.replace("MM = 1_000_000\n", "MM = 1_000_000\nGRIDX = set(x for x in os.environ.get('GRIDX', '').split(',') if x)  # pcb-2cs8: ARC, HOLE, MASK\n", 1)
old = "            pts = [(d.GetStart(), d.GetArcMid()), (d.GetArcMid(), d.GetEnd())]\n"
new = '''            if "ARC" in GRIDX:
                pts = _arc_chords(d)
            else:
                pts = [(d.GetStart(), d.GetArcMid()), (d.GetArcMid(), d.GetEnd())]
'''
assert old in s
s = s.replace(old, new, 1)
helper = '''
def _arc_chords(d, sag=0.01 * MM):
    """pcb-2cs8 ARC: chords of the arc start-mid-end with a sagitta of at most `sag` (at least 2 chords)."""
    a, m, b = d.GetStart(), d.GetArcMid(), d.GetEnd()
    ax, ay, mx, my, bx, by = a.x, a.y, m.x, m.y, b.x, b.y
    det = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
    if abs(det) < 1e-9:
        return [(a, m), (m, b)]
    ux = ((ax * ax + ay * ay) * (my - by) + (mx * mx + my * my) * (by - ay) + (bx * bx + by * by) * (ay - my)) / det
    uy = ((ax * ax + ay * ay) * (bx - mx) + (mx * mx + my * my) * (ax - bx) + (bx * bx + by * by) * (mx - ax)) / det
    r = math.hypot(ax - ux, ay - uy)
    a0, am, a1 = (math.atan2(y - uy, x - ux) for x, y in ((ax, ay), (mx, my), (bx, by)))
    two = 2 * math.pi
    d1 = (am - a0) % two
    d2 = (a1 - am) % two
    if d1 + d2 > two:           # clockwise: sweep the other way
        d1, d2 = d1 - two, d2 - two if d2 else 0
        d1 = -((a0 - am) % two)
        d2 = -((am - a1) % two)
    sweep = d1 + d2
    step = 2 * math.acos(max(-1.0, 1 - sag / r)) if r > sag else math.pi / 2
    n = max(2, int(math.ceil(abs(sweep) / step)))
    ring = [_V(ux + r * math.cos(a0 + sweep * k / n), uy + r * math.sin(a0 + sweep * k / n)) for k in range(n + 1)]
    return list(zip(ring[:-1], ring[1:]))

'''
s = s.replace("\ndef main():\n", helper + "\ndef main():\n", 1)
marker = "    # edge keepout\n"
block = '''    if "HOLE" in GRIDX or "MASK" in GRIDX:  # pcb-2cs8: drilled-hole and mask-opening rules
        hclr, h2h = int(ds.m_HoleClearance), int(ds.m_HoleToHoleMin)
        pm = int(ds.m_SolderMaskExpansion)
        holes = []   # (x, y, radius, netcode)
        for pd in board.GetPads():
            dz = pd.GetDrillSize()
            if max(dz.x, dz.y) > 0:
                holes.append((pd.GetPosition().x, pd.GetPosition().y, max(dz.x, dz.y) / 2, pd.GetNetCode()))
        for tr in board.GetTracks():
            if tr.Type() == pcbnew.PCB_VIA_T:
                holes.append((tr.GetPosition().x, tr.GetPosition().y, tr.GetDrillValue() / 2, tr.GetNetCode()))
        if "HOLE" in GRIDX:
            for hx, hy, hr, hn in holes:
                cx_, cy_ = cell(_V(hx, hy))
                if hn != netcode:   # track of another net: edge to hole wall >= hole clearance
                    for i in range(nl):
                        _stamp(blk[i], cx_, cy_, (hr + hclr + w / 2 + slack) / pitch)
                    # a new via's drill wall to the other net's copper is covered by via_d/2 + c below; its hole wall:
                    _stamp(vblk, cx_, cy_, (hr + hclr + via_dr / 2 + slack) / pitch)
                _stamp(vblk, cx_, cy_, (hr + h2h + via_dr / 2 + slack) / pitch)   # hole to hole, same net too
            for it in items.values():   # new via drill vs other-net copper: wall to copper >= hole clearance
                if it.GetNetCode() == netcode:
                    continue
                if isinstance(it, pcbnew.PCB_TRACK) and it.Type() != pcbnew.PCB_VIA_T:
                    s, en = it.GetStart(), it.GetEnd()
                    _capsule(vblk, s.x, s.y, en.x, en.y, ox, oy, pitch, it.GetWidth() / 2 + hclr + via_dr / 2 + slack)
                elif not isinstance(it, pcbnew.PCB_TRACK):
                    bx = it.GetBoundingBox()
                    acc = int(hclr + via_dr / 2 + slack)
                    cx0, cy0 = (bx.GetX() - acc - ox) // pitch, (bx.GetY() - acc - oy) // pitch
                    cx1, cy1 = (bx.GetRight() + acc - ox) // pitch + 1, (bx.GetBottom() + acc - oy) // pitch + 1
                    for yy in range(max(0, cy0), min(H, cy1 + 1)):
                        for xx in range(max(0, cx0), min(W, cx1 + 1)):
                            if not vblk[yy, xx] and it.HitTest(_V(ox + xx * pitch, oy + yy * pitch), acc):
                                vblk[yy, xx] = True
        if "MASK" in GRIDX:
            mfront, mback = pcbnew.F_Mask, pcbnew.B_Mask
            for it in items.values():
                if it.GetNetCode() == netcode:
                    continue
                if isinstance(it, pcbnew.PCB_TRACK):
                    if it.Type() != pcbnew.PCB_VIA_T:
                        continue
                    wd = it.GetWidth(layers[0])
                    ok_l = []
                    for i, l in enumerate(layers):
                        ml = mfront if l == pcbnew.F_Cu else (mback if l == pcbnew.B_Cu else None)
                        try:
                            if ml is not None and not it.IsTented(ml):
                                ok_l.append(i)
                        except Exception:  # noqa: BLE001
                            pass
                    mg = pm + int(0.01 * MM)
                    if mg > c and ok_l:
                        for i in ok_l:
                            _stamp(blk[i], *cell(it.GetPosition()), (wd / 2 + mg + w / 2 + slack) / pitch)
                        _stamp(vblk, *cell(it.GetPosition()), (wd / 2 + mg + via_d / 2 + slack) / pitch)
                    continue
                for i, l in enumerate(layers):
                    ml = mfront if l == pcbnew.F_Cu else (mback if l == pcbnew.B_Cu else None)
                    if ml is None or not it.GetLayerSet().Contains(ml) or not it.GetLayerSet().Contains(l):
                        continue
                    mg = int(it.GetSolderMaskExpansion(l)) + int(0.01 * MM)
                    if mg <= c:
                        continue
                    bx = it.GetBoundingBox()
                    for arr, extra in ((blk[i], w / 2), (vblk, via_d / 2)):
                        acc = int(mg + extra + slack)
                        cx0, cy0 = (bx.GetX() - acc - ox) // pitch, (bx.GetY() - acc - oy) // pitch
                        cx1, cy1 = (bx.GetRight() + acc - ox) // pitch + 1, (bx.GetBottom() + acc - oy) // pitch + 1
                        for yy in range(max(0, cy0), min(H, cy1 + 1)):
                            for xx in range(max(0, cx0), min(W, cx1 + 1)):
                                if not arr[yy, xx] and it.HitTest(_V(ox + xx * pitch, oy + yy * pitch), acc):
                                    arr[yy, xx] = True
'''
assert marker in s
s = s.replace(marker, block + marker, 1)
p.write_text(s)
