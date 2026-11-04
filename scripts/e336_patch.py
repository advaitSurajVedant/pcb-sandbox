import re
p="router/fr_keepout/lane_ribbon_lay.py"
s=open(p).read()
# option parse
s=s.replace("""    for g in order:
        LAYS = (pcbnew.B_Cu""","""    _gorder = list(order)
    for g in order:
        _gi = _gorder.index(g)
        _only = _E.get("E336_ONLY", "")
        _on = _only == "" or int(_only) == _gi
        EXT = _E.get("E336_EXT", "trunk") if _on else "trunk"      # E336: trunk | block | pins
        SPLIT = (_E.get("E336_SPLIT", "") == "1") if _on else False   # E336: whole-bundle layer change at the block
        LAYS = (pcbnew.B_Cu""",1)
s=s.replace("""        t_s += 1.5
        fx_, fy_ = box(fparts)""","""        t_s += {"trunk": 1.5, "block": 0.5, "pins": 0.0}[EXT]
        if EXT == "pins":
            t_s = 0.0
        fx_, fy_ = box(fparts)""",1)
s=s.replace("""        t_e -= 1.5
        rec.update(run_mm""","""        t_e -= {"trunk": 1.5, "block": 0.5, "pins": 0.0}[EXT]
        if EXT == "pins":
            t_e = D
        rec.update(run_mm""",1)
# split fallback
s=s.replace("""        if not path:
            rec.update(laid=False, why="no_path"); groups_out.append(rec); continue
        other =""","""        split_res = None
        if not path and SPLIT:
            for lay0 in LAYS:
                oth0 = pcbnew.B_Cu if lay0 == pcbnew.F_Cu else pcbnew.F_Cu
                oA = pad_mask(lay0, skip, clr) | edge | laid_masks[lay0]
                oB = pad_mask(oth0, skip, clr) | edge | laid_masks[oth0]
                ii_, jj_ = np.mgrid[0:H, 0:W]
                proj = ((X0 + jj_ * G - cn[0]) * ux + (Y0 + ii_ * G - cn[1]) * uy)
                for fr in (0.5, 0.35, 0.65):
                    cut = t_s + fr * (t_e - t_s)
                    obst = np.where(proj < cut, oA, oB)
                    free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]
                    lab_ = label(np.any(free_, axis=0), structure=np.ones((3, 3), int))[0]
                    for tp in (8.0, 0.5):
                        cand = search(obst, Wr, ridx(cn[0] + ux * t_s, cn[1] + uy * t_s), ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp, free_, lab_)
                        if not cand:
                            break
                        if len(cand) * G < MIN_RUN:
                            continue
                        ds_ = path_dirs(cand)
                        P_ = simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)
                        nx, ny = -(P_[1][1] - P_[0][1]), P_[1][0] - P_[0][0]
                        nn = math.hypot(nx, ny) or 1e-9; nx, ny = nx / nn, ny / nn
                        ax0, ay0 = P_[0]
                        uw2 = sorted(uw, key=lambda u: (u[0][0] - ax0) * nx + (u[0][1] - ay0) * ny)
                        polys = [offset_pts(P_, (k - (n - 1) / 2) * pe) for k in range(n)]
                        CUR_OWN[:] = [u[2].GetNetCode() for u in uw2]
                        vd = tomm(nc.GetViaDiameter()) if nc else 0.6
                        r_ = row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid, lay0, oth0, accepted)
                        if r_[0] is not None:
                            split_res = (cand, lay0, ds_, uw2, polys, P_, r_)
                            break
                    if split_res:
                        break
                if split_res:
                    break
            if split_res:
                path, lay, ds, uw, polys, P_, _r = split_res[0], split_res[1], split_res[2], split_res[3], split_res[4], split_res[5], split_res[6]
        if not path:
            rec.update(laid=False, why="no_path"); groups_out.append(rec); continue
        other =""",1)
s=s.replace("""        if ROWS_FILE:
            gparts""","""        if ROWS_FILE or split_res:
            gparts""",1)
s=s.replace("""            rowmatch = [r_ for r_ in json.load(open(ROWS_FILE))["rows"] if r_["a"] in gparts and r_["b"] in gparts]""","""            rowmatch = [r_ for r_ in json.load(open(ROWS_FILE))["rows"] if r_["a"] in gparts and r_["b"] in gparts] if ROWS_FILE else []
            if split_res:
                rowmatch = rowmatch or [dict(a="x", b="y")]""",1)
open(p,"w").write(s)
