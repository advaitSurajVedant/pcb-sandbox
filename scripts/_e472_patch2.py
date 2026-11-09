p = 'scripts/e472_s1.py'
s = open(p).read()
FUN = '''def funnel_end(bb, e, lay, eg, rank, fr, sl):
    """taper by funnel: each lane leaves its pin at the pin's own lateral position (through the pad gaps) straight out for s mm, then converges at <=45 deg to the ribbon pitch; band from there.
    returns (eg2, lanes2, pre, t, status) or None"""
    n = bb["n"]; pcs = bb["pc" + e]; C, d, ln = eg["C"], eg["d_out"], eg["ln"]
    cc_ = C[0] * ln[0] + C[1] * ln[1]
    q = {i: pcs[i][0] * ln[0] + pcs[i][1] * ln[1] - cc_ for i in range(n)}
    o = {i: (rank[i] - (n - 1) / 2) * pe for i in range(n)}
    conv = max(abs(q[i] - o[i]) for i in range(n)) + 0.25
    for s_ in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
        P = {i: (C[0] + ln[0] * q[i], C[1] + ln[1] * q[i]) for i in range(n)}
        P2 = {i: (P[i][0] + d[0] * s_, P[i][1] + d[1] * s_) for i in range(n)}
        T0 = (C[0] + d[0] * (s_ + conv), C[1] + d[1] * (s_ + conv))
        tl = {i: (T0[0] + ln[0] * o[i], T0[1] + ln[1] * o[i]) for i in range(n)}
        if not all((s_ == 0 or los(sl[lay], P[i], P2[i])) and los(sl[lay], P2[i], tl[i]) for i in range(n)): continue
        eg2 = dict(eg, C=T0)
        t, st = taper_end(eg2, tl, fr, sl, lay, n)
        if t is None: continue
        pre = {i: ([P[i]] if s_ == 0 else [P[i], P2[i]]) for i in range(n)}
        return eg2, tl, pre, t, "funnel(s=%.1f)" % s_
    return None


def try_option(bb, la, lb, fields):'''
s = s.replace("def try_option(bb, la, lb, fields):", FUN, 1)
s = s.replace('''    info = dict(la=LN[la], lb=LN[lb], end_a=sa, end_b=sb, t_a=ta, t_b=tb)
    if ta is None or tb is None:''', '''    prea = preb = None
    if ta is None:
        fz = funnel_end(bb, "a", la, ega, ega["rank"], fr, sl)
        if fz: ega, pa_, prea, ta, sa = fz
    if tb is None:
        fz = funnel_end(bb, "b", lb, egb, ega["rank"], fr, sl)
        if fz: egb, pb_, preb, tb, sb = fz
    info = dict(la=LN[la], lb=LN[lb], end_a=sa, end_b=sb, t_a=ta, t_b=tb)
    if ta is None or tb is None:''', 1)
s = s.replace('res = dict(kind="hop", Q1=Q1,', 'res = dict(prea=prea, preb=preb, kind="hop", Q1=Q1,')
s = s.replace('res = dict(kind="one", Q=Q,', 'res = dict(prea=prea, preb=preb, kind="one", Q=Q,')
s = s.replace('''            L1 = offset_lim(res["Q"], o)
''', '''            L1 = offset_lim(res["Q"], o)
            if res["prea"]: L1 = res["prea"][i] + L1
            if res["preb"]: L1 = L1 + res["preb"][i][::-1]
''', 1)
s = s.replace('''            L1 = offset_lim(res["Q1"], o) + [vpos]; L2 = [vpos] + offset_lim(res["Q2"], o)
''', '''            L1 = offset_lim(res["Q1"], o) + [vpos]; L2 = [vpos] + offset_lim(res["Q2"], o)
            if res["prea"]: L1 = res["prea"][i] + L1
            if res["preb"]: L2 = L2 + res["preb"][i][::-1]
''', 1)
open(p, 'w').write(s)
