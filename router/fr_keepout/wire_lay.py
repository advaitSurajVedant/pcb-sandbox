"""E338 (E338_LAY=W): lay a group wire by wire. Wire 0 gets its own grid path (single-wire width); each next wire follows the
previous laid wire's path offset by one pitch on the same side (hard follow); where the offset cell is blocked it detours by the
shortest path that rejoins the offset where it is free again; the layer changes where the first wire's does, one via per wire,
staggered along the track. Called from lane_ribbon_lay.main with a namespace C of its helpers. No pcbnew calls here."""
import math, time
import numpy as np
from scipy.ndimage import binary_dilation, label
from scipy.spatial import cKDTree

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def dir_of(dx, dy):
    return int(round(math.atan2(dy, dx) / (math.pi / 4))) % 8


def lay_group(C):
    """-> dict(uw=sorted wires, wires=[dict(k, pts, layer, pts2, layer2, via)], fol_mm, tot_mm, kind, fails={reason: n})."""
    G, w, clr, pe, vd = C.G, C.w, C.clr, C.pe, C.vd
    Ww = w + 2 * clr
    ux, uy = C.ux, C.uy
    nx0, ny0 = -uy, ux
    cn = C.cn
    uw = sorted(C.uw, key=lambda u: (u[0][0] - cn[0]) * nx0 + (u[0][1] - cn[1]) * ny0)
    n = len(uw)
    s0 = (cn[0] + ux * C.t_s, cn[1] + uy * C.t_s)
    e0 = (cn[0] + ux * C.t_e, cn[1] + uy * C.t_e)
    off = lambda k: (k - (n - 1) / 2) * pe
    H, W = C.H, C.W
    ridx = C.ridx
    skip = {u[2].GetNetCode() for u in uw}
    vc = vd + clr
    m_ph = max(1, math.ceil(vc / pe - 1e-9))
    dl = math.sqrt(max(vc * vc - pe * pe, 0.0)) if m_ph > 1 or pe < vc else 0.0
    if m_ph > 1 and dl == 0.0:
        dl = 0.1
    mg_pad = vd / 2 + clr - 0.03
    hw = int(math.ceil((w / 2 + clr) / G))
    pad_boxes = []
    for pd in C.allpads:
        bb = pd.GetBoundingBox()
        pad_boxes.append((C.tomm(bb.GetLeft()) - mg_pad, C.tomm(bb.GetRight()) + mg_pad, C.tomm(bb.GetTop()) - mg_pad,
                          C.tomm(bb.GetBottom()) + mg_pad, pd.GetNetCode()))

    def fail(reason, fails):
        C.DBG.append("W_" + reason)
        fails[reason] = fails.get(reason, 0) + 1

    def paint_poly(mask, pts, half):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            m = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
            for q in range(m + 1):
                i, j = ridx(x1 + (x2 - x1) * q / m, y1 + (y2 - y1) * q / m)
                mask[max(i - half, 0):i + half + 1, max(j - half, 0):j + half + 1] = True

    def run_attempt(kind, lay0, cutv):
        oth = C.B_Cu if lay0 == C.F_Cu else C.F_Cu
        split = kind == "split"
        fails = {}
        base = {lay0: C.pad_mask(lay0, skip, clr) | C.edge | C.laid_masks[lay0]}
        if split:
            base[oth] = C.pad_mask(oth, skip, clr) | C.edge | C.laid_masks[oth]
        full = {}
        for L, ob in base.items():
            fr = [~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
            if C.cm is not None:
                fr = [np.logical_and(f_, C.cm) for f_ in fr]
            full[L] = fr
        Mg = {L: np.zeros((H, W), bool) for L in base}
        gp = {L: [] for L in base}
        vias_g = []
        proj_of = lambda p: (p[0] - cn[0]) * ux + (p[1] - cn[1]) * uy
        wires = []
        fol_mm = tot_mm = 0.0
        last = None   # (k, full polyline)

        def layer_at(p, cut):
            return lay0 if (not split or proj_of(p) < cut) else oth

        def free_win(i0, i1, j0, j1, cut, clear):
            if not split:
                ob = (base[lay0] | Mg[lay0])[i0:i1, j0:j1]
            else:
                ii_, jj_ = np.mgrid[i0:i1, j0:j1]
                pr = (C.X0 + jj_ * G - cn[0]) * ux + (C.Y0 + ii_ * G - cn[1]) * uy
                ob = np.where(pr < cut, (base[lay0] | Mg[lay0])[i0:i1, j0:j1], (base[oth] | Mg[oth])[i0:i1, j0:j1])
            ob = ob.copy()
            for (ci, cj) in clear:
                ob[max(ci - i0 - 3, 0):max(ci - i0 + 4, 0), max(cj - j0 - 3, 0):max(cj - j0 + 4, 0)] = False
            fr = [~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
            if C.cm is not None:
                fr = [np.logical_and(f_, C.cm[i0:i1, j0:j1]) for f_ in fr]
            return ob, fr

        def cells_to_pts(path, i0, j0):
            return [(C.X0 + (c[1] + j0) * G, C.Y0 + (c[0] + i0) * G) for c in path]

        def own_path(S, E, cut, win_mm):
            ia, ib = ridx(*S), ridx(*E)
            r = int(win_mm / G)
            i0, i1 = max(min(ia[0], ib[0]) - r, 0), min(max(ia[0], ib[0]) + r + 1, H)
            j0, j1 = max(min(ia[1], ib[1]) - r, 0), min(max(ia[1], ib[1]) + r + 1, W)
            ob, fr = free_win(i0, i1, j0, j1, cut, [ia, ib])
            sl, el = (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0)
            lab = label(np.any(fr, axis=0), structure=np.ones((3, 3), int))[0]
            for tp in (8.0, 0.5):
                cand = C.search(ob, Ww, sl, el, tp, fr, lab)
                if not cand:
                    return None
                if len(cand) > 1 or True:
                    return cells_to_pts(cand, i0, j0)
            return None

        def sample(poly):
            out = []
            d = 0
            for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
                L = math.hypot(x2 - x1, y2 - y1)
                if L < 1e-6:
                    continue
                m = max(1, int(math.ceil(L / G)))
                d = dir_of(x2 - x1, y2 - y1)
                for q in range(m):
                    out.append(((x1 + (x2 - x1) * q / m, y1 + (y2 - y1) * q / m), d))
            out.append((poly[-1], d))
            return out

        def follow(ref, mult, cut, k):
            """polyline of wire k following ref offset by mult*pe; -> (poly, followed_mm) or (None, why)."""
            op = C.offset_pts(C.simplify(ref, 0.1), mult * pe)
            smp = sample(op)
            ok = []
            for (p, d) in smp:
                i, j = ridx(*p)
                L = layer_at(p, cut)
                ok.append(0 <= i < H and 0 <= j < W and bool(full[L][d][i, j]))
            if not ok[0]:
                return None, "start_blocked"
            pts = []
            i = 0
            fol = 0.0
            M = len(smp)
            while i < M:
                if ok[i]:
                    if pts:
                        fol += math.hypot(smp[i][0][0] - pts[-1][0], smp[i][0][1] - pts[-1][1]) if ok[i - 1] else 0.0
                    pts.append(smp[i][0]); i += 1
                    continue
                cands = [r for r in range(i + 1, M) if ok[r] and not ok[r - 1]]
                done = False
                for r in cands[:6]:
                    a, b = pts[-1], smp[r][0]
                    if layer_at(a, cut) != layer_at(b, cut):
                        continue
                    ia, ib = ridx(*a), ridx(*b)
                    rr = 24
                    i0, i1 = max(min(ia[0], ib[0]) - rr, 0), min(max(ia[0], ib[0]) + rr + 1, H)
                    j0, j1 = max(min(ia[1], ib[1]) - rr, 0), min(max(ia[1], ib[1]) + rr + 1, W)
                    ob, fr = free_win(i0, i1, j0, j1, cut, [ia, ib])
                    cand = C.search(ob, Ww, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, None)
                    if cand:
                        dp = C.simplify(cells_to_pts(cand, i0, j0), 0.08)
                        pts += dp[1:-1]
                        i = r
                        done = True
                        break
                if not done:
                    return None, "follow_blocked"
            return pts, fol

        def split_poly(poly, cut):
            """-> (first, second, via) or (poly, None, None) if no crossing; None if >1 crossing."""
            if not split:
                return poly, None, None
            cr = []
            for a_, (p, q) in enumerate(zip(poly, poly[1:])):
                pa, pb = proj_of(p) - cut, proj_of(q) - cut
                if (pa < 0) != (pb < 0):
                    cr.append((a_, pa / (pa - pb)))
            if len(cr) > 1:
                return None
            if not cr:
                return poly, None, None
            a_, t = cr[0]
            p, q = poly[a_], poly[a_ + 1]
            v = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            return poly[:a_ + 1] + [v], [v] + poly[a_ + 1:], v

        def check(k, first, second, via, ly1):
            net = uw[k][2].GetNetCode()
            pcs = [(first, ly1)] + ([(second, oth if ly1 == lay0 else lay0)] if second is not None else [])
            for pts, L in pcs:
                if len(pts) < 2 or sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) < 1e-3:
                    continue
                acc = {L: list(C.accepted.get(L, [])) + gp.get(L, [])}
                C.CUR_OWN[:] = []
                if not C.valid([pts], L, {net}, w, clr, acc):
                    return "valid_" + (C.DBG[-1].split(" ")[0] if C.DBG else "?")
            if via is not None:
                for (l_, r_, t_, b_, nc_) in pad_boxes:
                    if nc_ != net and l_ < via[0] < r_ and t_ < via[1] < b_:
                        return "via_pad"
                if any(math.hypot(via[0] - v[0], via[1] - v[1]) < vc - 0.03 for v in vias_g):
                    return "via_via"
                need = vd / 2 + w / 2 + clr - 0.03
                for L in gp:
                    for other in list(C.accepted.get(L, [])) + gp[L]:
                        if cKDTree(C.dense(other)).query(via, k=1)[0] < need:
                            return "via_wire"
            return None

        for k in range(n):
            if time.time() > C.deadline:
                fail("timeout", fails)
                break
            cut = None
            if split:
                cut = cutv + (len(wires) % m_ph) * dl
            S = (s0[0] + nx0 * off(k), s0[1] + ny0 * off(k))
            E = (e0[0] + nx0 * off(k), e0[1] + ny0 * off(k))
            poly = None
            fol = 0.0
            if last is not None:
                poly, fol = follow(last[1], k - last[0], cut, k)
                if poly is None:
                    fail(fol, fails)
                    fol = 0.0
            if poly is None:
                if last is None:
                    ia, ib = ridx(*S), ridx(*E)
                    if split:
                        ii_, jj_ = np.mgrid[0:H, 0:W]
                        pr = (C.X0 + jj_ * G - cn[0]) * ux + (C.Y0 + ii_ * G - cn[1]) * uy
                        fr = [np.where(pr < cut, full[lay0][d], full[oth][d]) for d in range(8)]
                    else:
                        fr = full[lay0]
                    lab = label(np.any(fr, axis=0), structure=np.ones((3, 3), int))[0]
                    cand = None
                    for tp in (8.0, 0.5):
                        cand = C.search(np.zeros((H, W), bool), Ww, ia, ib, tp, fr, lab)
                        if cand:
                            break
                    pp = C.simplify([(C.X0 + c[1] * G, C.Y0 + c[0] * G) for c in cand], 0.1) if cand else None
                else:
                    pp = own_path(S, E, cut, 10.0)
                    if pp:
                        pp = C.simplify(pp, 0.1)
                    fol = 0.0
                if not pp or len(pp) < 2:
                    fail("nopath1" if last is None else "nopath_own", fails)
                    continue
                poly = pp
                fol = 0.0
            sp = split_poly(poly, cut)
            if sp is None:
                fail("multi_cross", fails)
                continue
            first, second, via = sp
            err = check(k, first, second, via, lay0)
            if err:
                fail(err, fails)
                continue
            L1 = lay0
            L2 = oth
            gp[L1].append(first)
            paint_poly(Mg[L1], first, 0)
            if second is not None:
                gp[L2].append(second)
                paint_poly(Mg[L2], second, 0)
                vias_g.append(via)
            lng = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(poly, poly[1:]))
            tot_mm += lng
            fol_mm += min(fol, lng)
            wires.append(dict(k=k, pts=first, layer=L1, pts2=second, layer2=L2 if second is not None else None, via=via, full=poly))
            last = (k, poly)
        return dict(uw=uw, wires=wires, fol_mm=fol_mm, tot_mm=tot_mm, kind="%s%s" % (kind, "F" if lay0 == C.F_Cu else "B"), fails=fails)

    best = None
    allfails = {}
    for (kind, lay0, cutv) in C.tries:
        if time.time() > C.deadline:
            break
        r = run_attempt(kind, lay0, cutv)
        for a_, b_ in r["fails"].items():
            allfails[a_] = allfails.get(a_, 0) + b_
        if best is None or len(r["wires"]) > len(best["wires"]):
            best = r
        if len(r["wires"]) == n:
            break
    if best is None:
        best = dict(uw=uw, wires=[], fol_mm=0.0, tot_mm=0.0, kind="none", fails={})
    best["allfails"] = allfails
    return best
