p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
a = """    W, H = int((max(xs) - X0) / G) + 1, int((max(ys) - Y0) / G) + 1
"""
b = """    _bx = __import__("os").environ.get("E356_BOX", "")   # E356 SL: grid only inside this window (x0,y0,x1,y1), clamped to the board box
    if _bx:
        _b = [float(v) for v in _bx.split(",")]
        xs = [max(_b[0], min(xs)), min(_b[2], max(xs))]; ys = [max(_b[1], min(ys)), min(_b[3], max(ys))]
        X0, Y0 = min(xs), min(ys)
    W, H = int((max(xs) - X0) / G) + 1, int((max(ys) - Y0) / G) + 1
"""
assert s.count(a) == 1; s = s.replace(a, b)
a = "    _gorder = list(order)\n    for g in order:\n        _gi = _gorder.index(g)\n"
b = """    _gorder = list(order)
    _pre = _E.get("E356_PRE", "")   # E356 SL: copper laid by the coarse pass is replayed as obstacles + tracks
    if _pre:
        for ent in json.load(open(_pre)):
            wq, cq = ent["w"], ent["clr"]
            parts_ = [(ent["pts"], pcbnew.F_Cu if ent["layer"] == "F.Cu" else pcbnew.B_Cu)]
            if "via" in ent:
                parts_.append((ent["pts2"], pcbnew.F_Cu if ent["layer2"] == "F.Cu" else pcbnew.B_Cu))
            nc_ = board.FindNet(ent["net"]).GetNetCode()
            for pts_, ly_ in parts_:
                rr = int(math.ceil((wq / 2 + cq) / G)) + 1
                for (x1, y1), (x2, y2) in zip(pts_, pts_[1:]):
                    nn = max(1, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                    for q in range(nn + 1):
                        i_, j_ = ridx(x1 + (x2 - x1) * q / nn, y1 + (y2 - y1) * q / nn)
                        if -rr <= i_ < H + rr and -rr <= j_ < W + rr:
                            laid_masks[ly_][max(i_ - rr, 0):max(i_ + rr + 1, 0), max(j_ - rr, 0):max(j_ + rr + 1, 0)] = True
                    if math.hypot(x2 - x1, y2 - y1) >= 1e-4:
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                        t.SetWidth(mm(wq)); t.SetLayer(ly_); t.SetNetCode(nc_)
                        board.Add(t)
                accepted.setdefault(ly_, []).append(pts_)
            if "via" in ent:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(mm(ent["via"][0]), mm(ent["via"][1]))); v.SetWidth(mm(ent["vd"])); v.SetDrill(mm(ent["vdrill"]))
                v.SetNetCode(nc_); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                board.Add(v)
            lanes_out.append(ent)
    _only_g = _E.get("E356_GROUP", "")
    for g in order:
        _gi = _gorder.index(g)
        if _only_g != "" and int(_only_g) != _gi:
            groups_out.append(dict(laid=False, why="skip")); continue
"""
assert s.count(a) == 1; s = s.replace(a, b)
a = "        rec = dict(wires=n, bundles=len(g), part=S,"
b = "        _ee = [q for u in uw for q in (u[0], u[1])]\n        rec = dict(wires=n, bundles=len(g), part=S, ends=[min(q[0] for q in _ee), min(q[1] for q in _ee), max(q[0] for q in _ee), max(q[1] for q in _ee)],"
assert s.count(a) == 1; s = s.replace(a, b)
open(p, "w").write(s)
