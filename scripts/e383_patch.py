p = "router/fr_keepout/via_row.py"
s = open(p).read()
a = s.index("        ns = int((L - 2 * LEAD)")
b = s.index("        if not pairs:")
new = '''        ns = int((L - 2 * LEAD) / STEP) + 1
        ss = [LEAD + k * STEP for k in range(ns)]
        rad = vd / 2.0 + clr
        pairs, off, free0 = [], 0.0, False
        for off in OFFSETS:
            pts = [(ca[0] + u[0] * s_ + v[0] * off, ca[1] + u[1] * s_ + v[1] * off) for s_ in ss]
            bh = _blocked(pts, pads, home, hw, own)
            if not any(bh):
                if off == 0.0:
                    free0 = True
                    break
                continue
            bo = _blocked(pts, pads, other, hw, own)
            pairs = _find_pairs(pts, bh, bo, ns, u, n, pitch, vd, clr, pads, own, rad)
            if pairs:
                break
        if free0:
            rec["why"] = "home layer free"
            continue
'''
helper = '''
def _find_pairs(pts, bh, bo, ns, u, n, pitch, vd, clr, pads, own, rad):
    pairs, k = [], 0
    while k < ns:
        if not bh[k]:
            k += 1
            continue
        k2 = k
        while k2 + 1 < ns and bh[k2 + 1]:
            k2 += 1
        r1 = r2 = None
        kk = k - int(MARGIN / STEP) - 1
        while kk >= 0:
            if not bh[kk] and _foot_clear(row_positions(pts[kk], u, n, pitch, vd, clr), pads, own, rad):
                r1 = kk
                break
            kk -= 1
        kk = k2 + int(MARGIN / STEP) + 1
        while kk < ns:
            if not bh[kk] and _foot_clear(row_positions(pts[kk], u, n, pitch, vd, clr), pads, own, rad):
                r2 = kk
                break
            kk += 1
        if r1 is not None and r2 is not None and not any(bo[r1:r2 + 1]) and (not pairs or r1 > pairs[-1][1]):
            pairs.append((r1, r2))
        k = k2 + 1
    return pairs

'''
s = s[:a] + new + s[b:]
s = s.replace("\ndef plan_buses(", helper + "\ndef plan_buses(", 1)
s = s.replace("MARGIN = 0.3", "OFFSETS = (0.0, 1.0, -1.0, 2.0, -2.0, 3.0, -3.0, 4.5, -4.5, 6.0, -6.0)  # mm, ribbon slid sideways\nMARGIN = 0.3", 1)
s = s.replace("t = (rank[i] - (n - 1) / 2.0) * pitch\n", "t = (rank[i] - (n - 1) / 2.0) * pitch + off\n")
open(p, "w").write(s)
