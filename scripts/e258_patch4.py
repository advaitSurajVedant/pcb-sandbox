from pathlib import Path
p = Path("/home/advait/pcb-sandbox/scripts/e258_build.py")
s = p.read_text()
a = s.index("        bad = None\n        stubs = []")
b = s.index("        if bad:\n            skipped.append")
new = '''        bad = None
        stubs = []
        gapS = W / 2 + clr + w / 2 + 0.05
        ends_cfg = (("a", pa, ca, ua, na, LA), ("b", pb, cb, ub, nb, LB))
        sol = {}
        for (e, pins, c, u, nv, L) in ends_cfg:
            LL = L if L < nl else 0
            reason = "stub blocked"
            for S0 in (0.0, 0.4, 0.9, 1.6, 2.5):
                for F in (0.3, 0.6, 1.0, 1.6):
                    S = (dA if e == "a" else dB) - 0.5 + S0 + 0.3
                    dm = S + F
                    Q = [(c[0] + u[0] * dm + nv[0] * off[i], c[1] + u[1] * dm + nv[1] * off[i]) for i in range(k)]
                    R = [(pins[i][0] + u[0] * S, pins[i][1] + u[1] * S) for i in range(k)]
                    P = (c[0] + u[0] * (dm + gapS), c[1] + u[1] * (dm + gapS))
                    segs = []
                    for j in range(k):
                        segs.append((nets[j], pins[j], R[j], L))
                        if math.hypot(Q[j][0] - R[j][0], Q[j][1] - R[j][1]) > 1e-3:
                            segs.append((nets[j], R[j], Q[j], L))
                    r = None
                    for (n_, x, y, L_) in segs:
                        if not idx.seg_ok(LL, x, y, w / 2, clr):
                            r = "stub blocked"
                            break
                        if any(o[2] == L and seg_d(x, y, o[0], o[1]) < w + clr for o in placed_stubs):
                            r = "stub vs stub"
                            break
                    if r is None:
                        for i1 in range(len(segs)):
                            for i2 in range(i1 + 1, len(segs)):
                                if segs[i1][0] != segs[i2][0] and seg_d(segs[i1][1], segs[i1][2], segs[i2][1], segs[i2][2]) < w + clr - 1e-6:
                                    r = "stub vs stub"
                    if r is None:
                        if not idx.ok(L, P[0], P[1], W / 2, clr):
                            r = "S pad blocked"
                        elif any(math.hypot(P[0] - o[0][0], P[1] - o[0][1]) < W / 2 + o[1] / 2 + clr for o in placed_pads):
                            r = "S pad vs S pad"
                        elif any(o[2] == L and ap._pt_seg(P[0], P[1], (o[0][0], o[0][1], o[1][0], o[1][1])) < W / 2 + clr + w / 2 for o in placed_stubs):
                            r = "S pad vs stub"
                        elif any(ap._pt_seg(P[0], P[1], (x[0], x[1], y[0], y[1])) < W / 2 + clr + w / 2 for (_, x, y, _) in segs if _ is not None and False):
                            r = "S pad vs stub"
                    if r is None:
                        sol[e] = (Q, P, segs)
                        break
                    reason = r
                if e in sol:
                    break
            if e not in sol:
                bad = reason
        if not bad:
            Qa, Pa, sa_ = sol["a"]
            Qb, Pb, sb2 = sol["b"]
            stubs = sa_ + sb2
'''
s = s[:a] + new + s[b:]
p.write_text(s)
