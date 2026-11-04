p = 'router/fr_keepout/e340_replay_lay.py'
s = open(p).read()

# 1. ribbon build before the wire loop
marker = "    for k, (ne, fe, p, q) in enumerate(uw):\n        net = p.GetNetname()\n        CUR_NET[0] = net\n"
assert s.count(marker) == 1
build = '''    RIB = {}   # E352: wire index -> (offset path, layer)
    RS = dict(n_wires=len(uw), cand=0, leader_ok=0, leader_fail=0, offset=0, fallback=0, join_fail=0, check_fail=0)

    def search_ribbon(a, b, L, skip, hs):
        """one leader path at the bundle's full width: pads by the exact test at spread hs, the rest dilated by Ww + 2 hs."""
        ia, ib = C.ridx(*a), C.ridx(*b)
        r = int(12.0 / G)
        i0, i1 = max(min(ia[0], ib[0]) - r, 0), min(max(ia[0], ib[0]) + r + 1, H)
        j0, j1 = max(min(ia[1], ib[1]) - r, 0), min(max(ia[1], ib[1]) + r + 1, W)
        Wl = Ww + 2 * hs
        ob = (C.edge | C.laid_masks[L])[i0:i1, j0:j1] | Mg[L][i0:i1, j0:j1]
        pf = C.pad_free(L, skip, hs, w / 2 + clr - 0.03 + float(_os.environ.get("E350_MARG", "0")), (i0, i1, j0, j1))[0]
        rc = int((hs + 1.0) / G)
        for (ci, cj) in (ia, ib):
            ob[max(ci - i0 - rc, 0):max(ci - i0 + rc + 1, 0), max(cj - j0 - rc, 0):max(cj - j0 + rc + 1, 0)] = False
            pf[max(ci - i0 - rc, 0):max(ci - i0 + rc + 1, 0), max(cj - j0 - rc, 0):max(cj - j0 + rc + 1, 0)] = True
        fr = [pf & ~binary_dilation(ob, structure=C.line_elem(d, Wl)) for d in range(8)]
        lab = label(np.any(fr, axis=0), structure=np.ones((3, 3), int))[0]
        cand = C.search(ob, Wl, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab, None)
        if not cand:
            return None
        pts = [(C.X0 + (c[1] + j0) * G, C.Y0 + (c[0] + i0) * G) for c in cand]
        return [a] + pts[1:-1] + [b]

    if arm == "S" and _os.environ.get("E352_RIBBON") == "1":
        info = {}
        for k, (ne, fe, p, q) in enumerate(uw):
            ent = DT.get(p.GetNetname(), {})
            segs = [s_ for s_ in ent.get("seg", []) if s_[4] in (C.F_Cu, C.B_Cu)]
            P = (C.tomm(p.GetPosition().x), C.tomm(p.GetPosition().y))
            Q = (C.tomm(q.GetPosition().x), C.tomm(q.GetPosition().y))
            dp = designer_path(segs, ent.get("via", []), P, Q) if segs else None
            if dp is None or len(dp[0]) != 1:
                continue
            pts, L = dp[0][0]
            h, t = cut_ends(pts, P, Q)
            if t - h < 1:
                continue
            info[k] = (pts[h], pts[t], L, p.GetNetCode())
        byL = {}
        for k, v in info.items():
            byL.setdefault(v[2], []).append(k)
        if byL:
            L = max(byL, key=lambda x: len(byL[x]))
            ks = byL[L]
            RS["cand"] = len(ks)
            if len(ks) >= 3:
                a = (sum(info[k][0][0] for k in ks) / len(ks), sum(info[k][0][1] for k in ks) / len(ks))
                b = (sum(info[k][1][0] for k in ks) / len(ks), sum(info[k][1][1] for k in ks) / len(ks))
                pe_ = C.pe
                hs = (len(ks) - 1) * pe_ / 2
                lead = search_ribbon(a, b, L, {info[k][3] for k in ks}, hs)
                if lead is None or len(lead) < 2:
                    RS["leader_fail"] = 1
                else:
                    RS["leader_ok"] = 1
                    (x1, y1), (x2, y2) = lead[0], lead[1]
                    ln = math.hypot(x2 - x1, y2 - y1) or 1e-9
                    nx, ny = -(y2 - y1) / ln, (x2 - x1) / ln
                    ks.sort(key=lambda k: (info[k][0][0] - a[0]) * nx + (info[k][0][1] - a[1]) * ny)
                    for r_, k in enumerate(ks):
                        RIB[k] = (C.offset_pts(lead, (r_ - (len(ks) - 1) / 2) * pe_), L)

'''
s = s.replace(marker, build + marker)

# 2. per-wire use
a = '''        if len(pieces) > 2 and _os.environ.get("E346_MULTIVIA") != "1":
            fail("multivia"); continue
'''
assert s.count(a) == 1
rib = '''        rib_done = False
        if k in RIB:   # E352: this wire as an offset of the bundle's leader; only the pin-end joins are searched
            off, Lr = RIB[k]
            skip_r = {p.GetNetCode()}
            j1 = [P, off[0]] if math.hypot(P[0] - off[0][0], P[1] - off[0][1]) <= 2 * G else search_leg(P, off[0], Lr, skip_r)
            j2 = [off[-1], Q] if math.hypot(Q[0] - off[-1][0], Q[1] - off[-1][1]) <= 2 * G else search_leg(off[-1], Q, Lr, skip_r)
            if j1 is None or j2 is None:
                RS["join_fail"] += 1
            else:
                rpts = j1 + off[1:] + j2[1:]
                C.CUR_OWN[:] = []
                if C.valid([rpts], Lr, skip_r, w, clr, {Lr: list(C.accepted.get(Lr, [])) + gp[Lr]}) and edge_ok(rpts):
                    pieces, vs, rib_done = [(rpts, Lr)], [], True
                    RS["offset"] += 1
                else:
                    RS["check_fail"] += 1
            if not rib_done:
                RS["fallback"] += 1
'''
s = s.replace(a, rib + a.replace('if len(pieces) > 2', 'if not rib_done and len(pieces) > 2'))

a = '        if arm == "S":   # E347'
assert s.count(a) == 1
s = s.replace(a, '        if arm == "S" and not rib_done:   # E347')

# 3. stats out
a = "_fo.write(_j.dumps(dict(kind=\"legs\","
assert s.count(a) == 1
s = s.replace(a, "_fo.write(_j.dumps(dict(kind=\"legs\", rib=RS,")
a = "from router.fr_keepout"
open(p, 'w').write(s)
print("ok")
