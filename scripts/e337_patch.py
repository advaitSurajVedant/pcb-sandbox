p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
assert "E337" not in s
s = s.replace("    new = []\n    _gorder = list(order)\n", '''    new = []
    ORA = _E.get("E337_ORACLE", "")   # E337: "" = default | O = designer corridor + layers + via cut | L = designer layers + via cut only
    DT = {}
    if ORA:
        db_ = pcbnew.LoadBoard(_E["E337_DES"])
        for t_ in db_.GetTracks():
            nm_ = t_.GetNetname()
            ent_ = DT.setdefault(nm_, dict(seg=[], via=[]))
            if t_.Type() == pcbnew.PCB_VIA_T:
                ent_["via"].append((tomm(t_.GetPosition().x), tomm(t_.GetPosition().y)))
            else:
                ent_["seg"].append((tomm(t_.GetStart().x), tomm(t_.GetStart().y), tomm(t_.GetEnd().x), tomm(t_.GetEnd().y), t_.GetLayer()))
    _gorder = list(order)
''', 1)
ORA_BLOCK = '''        split_res = None
        if ORA:
            nets_ = [u[2].GetNetname() for u in uw]
            sg = [x for nn_ in nets_ for x in DT.get(nn_, {}).get("seg", []) if x[4] in (pcbnew.F_Cu, pcbnew.B_Cu)]
            vs = [v_ for nn_ in nets_ for v_ in DT.get(nn_, {}).get("via", [])]
            corr = np.zeros((H, W), bool)
            for x1, y1, x2, y2, _l in sg:
                m_ = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                for q_ in range(m_ + 1):
                    ii, jj = ridx(x1 + (x2 - x1) * q_ / m_, y1 + (y2 - y1) * q_ / m_)
                    if 0 <= ii < H and 0 <= jj < W:
                        corr[ii, jj] = True
            corr = binary_dilation(corr, iterations=2)
            lenl = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
            for x1, y1, x2, y2, l_ in sg:
                lenl[l_] += math.hypot(x2 - x1, y2 - y1)
            rec.update(ora_seg=len(sg), ora_vias=len(vs))
            if not sg:
                rec.update(laid=False, why="ora_nocopper"); groups_out.append(rec); continue
            cm = corr if ORA == "O" else None
            dom = max(lenl, key=lenl.get)
            vd = tomm(nc.GetViaDiameter()) if nc else 0.6
            tries = []
            if len(vs) >= 2:   # designer changes layer: cut = median via position along the run; first layer = designer's layer before it
                cutv = sorted((v_[0] - cn[0]) * ux + (v_[1] - cn[1]) * uy for v_ in vs)[len(vs) // 2]
                before = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
                for x1, y1, x2, y2, l_ in sg:
                    if ((x1 + x2) / 2 - cn[0]) * ux + ((y1 + y2) / 2 - cn[1]) * uy < cutv:
                        before[l_] += math.hypot(x2 - x1, y2 - y1)
                tries.append(("split", max(before, key=before.get), cutv))
            tries.append(("single", dom, None))
            tries.append(("single", pcbnew.B_Cu if dom == pcbnew.F_Cu else pcbnew.F_Cu, None))
            for kind, lay0, cutv in tries:
                if path or split_res:
                    break
                oth0 = pcbnew.B_Cu if lay0 == pcbnew.F_Cu else pcbnew.F_Cu
                oA = pad_mask(lay0, skip, clr) | edge | laid_masks[lay0]
                if kind == "split":
                    oB = pad_mask(oth0, skip, clr) | edge | laid_masks[oth0]
                    ii_, jj_ = np.mgrid[0:H, 0:W]
                    proj = ((X0 + jj_ * G - cn[0]) * ux + (Y0 + ii_ * G - cn[1]) * uy)
                    obst = np.where(proj < cutv, oA, oB)
                else:
                    obst = oA
                free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]
                if cm is not None:
                    free_ = [np.logical_and(f_, cm) for f_ in free_]
                lab_ = label(np.any(free_, axis=0), structure=np.ones((3, 3), int))[0]
                for tp in (8.0, 0.5):
                    cand = search(obst, Wr, ridx(cn[0] + ux * t_s, cn[1] + uy * t_s), ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp, free_, lab_)
                    if not cand:
                        DBG.append("ora_nopath_" + kind); break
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
                    if kind == "split":
                        r_ = row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid, lay0, oth0, accepted)
                        if r_[0] is None:
                            DBG.append("ora_rowsplit_" + str(r_[3])[:12]); continue
                        split_res = (cand, lay0, ds_, uw2, polys, P_, r_); break
                    elif valid(polys, lay0, skip, w, clr, accepted):
                        path, lay, ds, uw = cand, lay0, ds_, uw2; break
            if split_res:
                path, lay, ds, uw, polys, P_, _r = split_res
'''
old = "        for layer in LAYS:\n            obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]\n"
assert old in s
s = s.replace(old, ORA_BLOCK + "        for layer in (LAYS if not ORA else ()):\n            obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]\n", 1)
old2 = "        split_res = None\n        if not path and SPLIT:"
assert old2 in s
s = s.replace(old2, "        if not path and SPLIT and not ORA:", 1)
old3 = "    print(json.dumps(dict(rows=ROWS_INFO,"
assert old3 in s
s = s.replace(old3, "    import collections as _c\n    cnt_ = _c.Counter((x.split(' ')[0] if not x.startswith('rowdbg') else 'rowdbg') for x in DBG)\n    print(json.dumps(dict(dbg_counts=dict(cnt_), rows=ROWS_INFO,", 1)
open(p, "w").write(s)
