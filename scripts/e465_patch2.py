s = open("scripts/e465_lay.py").read()
a = s.index("    tol_used = None")
b = s.index("    HD.clear()\n    # lane-lane")
new = '''    def fit(poly, net):
        """shortest end trims (start first, then end) that minimise this lane's pad hits"""
        base = lane_h(poly, net)
        if base == 0:
            return poly, 0.0, 0
        best0 = (base, 0.0)
        for d in [x * 0.25 for x in range(1, 25)]:
            h = lane_h(trim(poly, d, 0), net)
            if h < best0[0]:
                best0 = (h, d)
            if h == 0:
                break
        p1 = trim(poly, best0[1], 0)
        best1 = (best0[0], 0.0)
        if best0[0] > 0:
            for d in [x * 0.25 for x in range(1, 25)]:
                h = lane_h(trim(p1, 0, d), net)
                if h < best1[0]:
                    best1 = (h, d)
                if h == 0:
                    break
        return trim(p1, 0, best1[1]), best0[1] + best1[1], best1[0]

    for tol in (0.3, 0.15, 0.08, 0.0):
        P = L.simplify(RAW, tol) if tol > 0 else list(RAW)
        order, polys = build(P)
        fits = [fit(polys[k], nets[i]) for k, i in enumerate(order)]
        if sum(f[2] for f in fits) == 0:
            break
    info["tol"] = tol
    hits = sum(f[2] for f in fits)
    trimmed = sum(f[1] for f in fits)
    final = [f[0] for f in fits]
'''
s = s[:a] + new + s[b:]
open("scripts/e465_lay.py", "w").write(s)
