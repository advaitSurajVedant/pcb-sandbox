p = 'scripts/e472_s1.py'
s = open(p).read()
s = s.replace("DP = dist_mm(pad_edge_mask(l, names))", "DP = dist_mm(pad_edge_mask(l, set()))")
s = s.replace("def taper_end(eg, lanes, fr, sl, lay, n):", "def taper_end(eg, lanes, fr, sl, lay, n):\n    tst = (n - 1) * pe / 2 + 0.25\n    BAND_T = [tst + 0.25 * k for k in range(0, 24)]")
CH = '''def chamfer(Q, omax):
    """cut each interior corner so the offset lanes keep their order: cut r = omax*tan(turn/2)+0.05, capped at half the adjacent segments; counts tight corners"""
    if len(Q) < 3: return Q, 0
    tight = 0; out = [Q[0]]
    for i in range(1, len(Q) - 1):
        a, b, c = Q[i - 1], Q[i], Q[i + 1]
        l1, l2 = math.dist(a, b), math.dist(b, c)
        u1 = ((b[0] - a[0]) / l1, (b[1] - a[1]) / l1); u2 = ((c[0] - b[0]) / l2, (c[1] - b[1]) / l2)
        cs = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1])); th = math.acos(cs)
        if th < math.radians(3): out.append(b); continue
        r = omax * math.tan(th / 2) + 0.05
        cap1 = l1 * (0.5 if i > 1 else 0.98); cap2 = l2 * (0.5 if i < len(Q) - 2 else 0.98)
        r2 = min(r, cap1, cap2)
        if r2 < r - 1e-9: tight += 1
        out += [(b[0] - u1[0] * r2, b[1] - u1[1] * r2), (b[0] + u2[0] * r2, b[1] + u2[1] * r2)]
    out.append(Q[-1])
    return dedupe(out), tight


def dedupe(P):'''
s = s.replace("def dedupe(P):", CH, 1)
s = s.replace('''        Q1 = dedupe([ega["C"], Ta] + X1[1:] if len(X1) > 1 else [ega["C"], Ta]) if True else None
''', '')
s = s.replace('''        res = dict(kind="hop", Q1=Q1,''', '''        om = (n - 1) * pe / 2
        Q1, t1 = chamfer(Q1, om); Q2, t2 = chamfer(Q2, om); info["tight"] = t1 + t2
        res = dict(kind="hop", Q1=Q1,''')
s = s.replace('''        res = dict(kind="one", Q=Q,''', '''        Q, tc = chamfer(Q, (n - 1) * pe / 2); info["tight"] = tc
        res = dict(kind="one", Q=Q,''')
s = s.replace('end_a=oinfo["end_a"],', 'tight=oinfo.get("tight"), end_a=oinfo["end_a"],')
open(p, 'w').write(s)
