import re
s = open("scripts/e465_lay.py").read()
s = s.replace('''                    P = L.simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)
                    ln = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
                    if best is None or ln < best[0]:
                        best = (ln, lay, P)''', '''                    RAW = [(X0 + c[1] * G, Y0 + c[0] * G) for c in cand]
                    P = L.simplify(RAW, 0.3)
                    ln = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
                    if best is None or ln < best[0]:
                        best = (ln, lay, P, RAW)''')
a = s.index("    ln, lay, P = best")
b = s.index("    for q in polys:\n        lanes_by_layer")
new = '''    ln, lay, P0, RAW = best
    nets_names = [board.GetNetInfo().GetNetItem(x).GetNetname() for x in nets]
    CURSET.clear(); CURSET.update(nets)

    def build(P):
        nx, ny = -(P[1][1] - P[0][1]), P[1][0] - P[0][0]
        nn = math.hypot(nx, ny) or 1e-9; nx /= nn; ny /= nn
        order = sorted(range(n), key=lambda i: (b["ends_a"][i][0] - P[0][0]) * nx + (b["ends_a"][i][1] - P[0][1]) * ny)
        polys = [L.offset_pts(P, (k - (n - 1) / 2) * pe) for k in range(n)]
        return order, polys

    def trim(poly, d0, d1):
        pts = list(poly)
        for end, d in ((0, d0), (1, d1)):
            if d <= 0: continue
            if end: pts.reverse()
            left = d
            while len(pts) > 2 and math.dist(pts[0], pts[1]) <= left:
                left -= math.dist(pts[0], pts[1]); pts.pop(0)
            L0, L1 = pts[0], pts[1]; sl = math.dist(L0, L1)
            if sl > left + 0.2:
                f = left / sl; pts[0] = (L0[0] + (L1[0] - L0[0]) * f, L0[1] + (L1[1] - L0[1]) * f)
            if end: pts.reverse()
        return pts

    def lane_h(poly, net):
        HD.clear()
        return lane_hits(poly, lay, net, [])

    tol_used = None
    for tol in (0.3, 0.15, 0.08, 0.0):
        P = L.simplify(RAW, tol) if tol > 0 else list(RAW)
        order, polys = build(P)
        if sum(lane_h(polys[k], nets[i]) for k, i in enumerate(order)) == 0 or tol == 0.0 or True:
            mid = sum(lane_h(trim(polys[k], 0, 0)[1:-1] if False else polys[k], nets[i]) for k, i in enumerate(order))
            tot_after = 0
            for k, i in enumerate(order):
                ok = False
                for d0 in [x * 0.25 for x in range(0, 25)]:
                    for d1 in [x * 0.25 for x in range(0, 25)]:
                        if d0 and d1 and False: pass
                        pl = trim(polys[k], d0, d1)
                        if lane_h(pl, nets[i]) == 0:
                            ok = True; break
                    if ok: break
                tot_after += 0 if ok else 1
            if tot_after == 0:
                tol_used = tol; break
    info["tol"] = tol_used if tol_used is not None else 0.0
    # final: apply minimal trims (shortest total) per lane, count residual hits
    hits = 0; HD.clear()
    P = L.simplify(RAW, info["tol"]) if info["tol"] > 0 else list(RAW)
    order, polys = build(P)
    final = []
    trimmed = 0.0
    for k, i in enumerate(order):
        bestp = None
        for d0 in [x * 0.25 for x in range(0, 25)]:
            for d1 in [x * 0.25 for x in range(0, 25)]:
                pl = trim(polys[k], d0, d1)
                if lane_h(pl, nets[i]) == 0 and (bestp is None or d0 + d1 < bestp[0]):
                    bestp = (d0 + d1, pl)
        if bestp is None:
            bestp = (0, polys[k]); hits += lane_h(polys[k], nets[i])
        trimmed += bestp[0]; final.append(bestp[1])
    HD.clear()
    # lane-lane and earlier-ribbon clearance
    for k in range(n):
        for kk in range(k + 1, n):
            if cKDTree(L._dense(final[kk])).query(L._dense(final[k]), k=1)[0].min() < w + clr - 0.03: hits += 1
        for q in lanes_by_layer[lay]:
            if cKDTree(L._dense(q)).query(L._dense(final[k]), k=1)[0].min() < w + clr - 0.03: hits += 1
    polys = final
    for k, i in enumerate(order):
        for p, q in zip(polys[k], polys[k][1:]):
            segs.append(dict(net=nets_names[i], layer="B.Cu" if lay == pcbnew.B_Cu else "F.Cu", w=w, a=[round(p[0], 4), round(p[1], 4)], b=[round(q[0], 4), round(q[1], 4)]))
    info["trimmed_mm"] = round(trimmed, 2)
    ln = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
'''
s = s[:a] + new + s[b:]
open("scripts/e465_lay.py", "w").write(s)
