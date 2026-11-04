f = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(f).read()
s = s.replace("def row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid_fn, lay, other, accepted):",
              "def row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid_fn, lay, other, accepted, target=None):", 1)
s = s.replace("        uc = min(max((us + ue) / 2, lo_p), hi_p)\n        score = abs(tot[s] + uc - tot[-1] / 2)",
              "        tg = tot[-1] / 2 if target is None else target * tot[-1]   # E353: target = designer's via row position (fraction of the path)\n        uc = min(max((us + ue) / 2 if target is None else tg - tot[s], lo_p), hi_p)\n        score = abs(tot[s] + uc - tg)", 1)
open(f, 'w').write(s)

f = 'router/fr_keepout/e340_replay_lay.py'
s = open(f).read()
anchor = "    for k, (ne, fe, p, q) in enumerate(uw):\n        net = p.GetNetname()\n        CUR_NET[0] = net"
assert s.count(anchor) == 1
new = '''    RIBV = {}   # E353: wire index -> (first part, second part, via, L1, L2): the ribbon changes layer as a group through one via row
    if arm == "S" and _os.environ.get("E352_RIBBON") == "1" and _os.environ.get("E353_ARM") in ("D", "P"):
        import sys as _sy3
        _lm3 = _sy3.modules[C.search.__module__]
        infoV = {}
        for k, (ne, fe, p, q) in enumerate(uw):
            ent = DT.get(p.GetNetname(), {})
            segs = [s_ for s_ in ent.get("seg", []) if s_[4] in (C.F_Cu, C.B_Cu)]
            P = (C.tomm(p.GetPosition().x), C.tomm(p.GetPosition().y))
            Q = (C.tomm(q.GetPosition().x), C.tomm(q.GetPosition().y))
            dp = designer_path(segs, ent.get("via", []), P, Q) if segs else None
            if dp is None or len(dp[0]) != 2 or len(dp[1]) != 1:
                continue
            (pa, La), (pb, Lb) = dp[0]
            if La == Lb:
                continue
            h, _ = cut_ends(pa, P, Q)
            _, t = cut_ends(pb, P, Q)
            infoV[k] = (pa[h], pb[t], (La, Lb), p.GetNetCode(), dp[1][0])
        RS["cand_v"] = len(infoV)
        byV = {}
        for k, v in infoV.items():
            byV.setdefault(v[2], []).append(k)
        if byV:
            LL = max(byV, key=lambda x: len(byV[x]))
            ks = byV[LL]
            RS["cand_v"] = len(ks)
            if len(ks) >= 3:
                a = (sum(infoV[k][0][0] for k in ks) / len(ks), sum(infoV[k][0][1] for k in ks) / len(ks))
                b = (sum(infoV[k][1][0] for k in ks) / len(ks), sum(infoV[k][1][1] for k in ks) / len(ks))
                hs = (len(ks) - 1) * C.pe / 2
                lead = search_ribbon(a, b, LL[0], {infoV[k][3] for k in ks}, hs)
                if lead is None or len(lead) < 2:
                    RS["v_leader_fail"] = 1
                else:
                    (x1, y1), (x2, y2) = lead[0], lead[1]
                    ln = math.hypot(x2 - x1, y2 - y1) or 1e-9
                    nx, ny = -(y2 - y1) / ln, (x2 - x1) / ln
                    ks.sort(key=lambda k: (infoV[k][0][0] - a[0]) * nx + (infoV[k][0][1] - a[1]) * ny)
                    polys = [C.offset_pts(lead, (r_ - (len(ks) - 1) / 2) * C.pe) for r_ in range(len(ks))]
                    tot_ = [0.0]
                    for u_, v_ in zip(lead, lead[1:]):
                        tot_.append(tot_[-1] + math.hypot(v_[0] - u_[0], v_[1] - u_[1]))
                    target = None
                    if _os.environ.get("E353_ARM") == "D":   # designer's via row: median projection of its vias on the leader, as a fraction
                        fr_ = []
                        for k in ks:
                            vx, vy = infoV[k][4][0], infoV[k][4][1]
                            bd, bf = 1e9, 0.5
                            for i_ in range(len(lead) - 1):
                                (ax_, ay_), (bx_, by_) = lead[i_], lead[i_ + 1]
                                dx_, dy_ = bx_ - ax_, by_ - ay_
                                l2 = dx_ * dx_ + dy_ * dy_ or 1e-9
                                tt = min(max(((vx - ax_) * dx_ + (vy - ay_) * dy_) / l2, 0.0), 1.0)
                                d_ = math.hypot(ax_ + tt * dx_ - vx, ay_ + tt * dy_ - vy)
                                if d_ < bd:
                                    bd, bf = d_, (tot_[i_] + tt * math.sqrt(l2)) / (tot_[-1] or 1e-9)
                            fr_.append(bf)
                        fr_.sort()
                        target = fr_[len(fr_) // 2]
                        RS["v_target"] = round(target, 3)
                    skipV = {infoV[k][3] for k in ks}
                    C.CUR_OWN[:] = []
                    accV = {LL[0]: list(C.accepted.get(LL[0], [])) + gp[LL[0]], LL[1]: list(C.accepted.get(LL[1], [])) + gp[LL[1]]}
                    first, second, vias_r, rinfo = _lm3.row_split(polys, lead, len(ks), C.pe, w, clr, vd, C.allpads, skipV, C.valid, LL[0], LL[1], accV, target)
                    if first is None:
                        RS["v_row_fail"] = str(rinfo)[:40]
                    else:
                        RS["v_row_ok"] = 1
                        RS["v_frac"] = rinfo["frac"]
                        for r_, k in enumerate(ks):
                            RIBV[k] = (first[r_], second[r_], vias_r[r_], LL[0], LL[1])
        RS["v_wires"] = len(RIBV)
    RS["v_offset"] = 0

'''
s = s.replace(anchor, new + anchor, 1)

anchor2 = "        if not rib_done and len(pieces) > 2 and _os.environ.get(\"E346_MULTIVIA\") != \"1\":"
assert s.count(anchor2) == 1
new2 = '''        if k in RIBV and not rib_done:   # E353: ribbon with a via row; head fan on the first layer, tail fan on the second
            f_, s_, v_, L1_, L2_ = RIBV[k]
            def _okL(pp, LL_):
                C.CUR_OWN[:] = []
                return len(pp) < 2 or (C.valid([pp], LL_, {p.GetNetCode()}, w, clr, {LL_: list(C.accepted.get(LL_, [])) + gp[LL_]}) and edge_ok(pp))
            def _fanL(A, B, LL_):
                if math.hypot(A[0] - B[0], A[1] - B[1]) <= 2 * G:
                    return [A, B]
                dx, dy = B[0] - A[0], B[1] - A[1]
                m_ = min(abs(dx), abs(dy))
                for c_ in ([A, B], [A, (B[0], A[1]), B], [A, (A[0], B[1]), B], [A, (A[0] + math.copysign(m_, dx), A[1] + math.copysign(m_, dy)), B]):
                    if _okL(c_, LL_):
                        return c_
                return None
            j1 = _fanL(P, f_[0], L1_); j2 = _fanL(s_[-1], Q, L2_)
            if j1 is not None and j2 is not None:
                pieces, vs, rib_done = [(j1 + f_[1:], L1_), (s_[:-1] + j2, L2_)], [v_], True
                if len(pieces[1][0]) and math.hypot(s_[0][0] - v_[0], s_[0][1] - v_[1]) > 1e-6:
                    pieces[1] = ([v_] + pieces[1][0], L2_)
                RS["v_offset"] += 1
'''
s = s.replace(anchor2, new2 + anchor2, 1)
open(f, 'w').write(s)
