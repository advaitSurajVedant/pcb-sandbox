p='router/core/spine.py'
s=open(p).read()
a=s.index('def fan_f(')
b=s.index('def _stubF(')
new='''def fan_f(legs, lanes, u, n, ch=0.5):
    """E250 arm F: per wire i -> (pts_xy, drop): points that replace the first `drop` points of the lane (lane listed from this end).
    Turn: the lane's first segment is not along u -> the wire goes straight on until it meets its own lane line, with a 45 degree
    chamfer (nested corners, no crossing). Else: straight on for d_i, then 45 degrees onto the lane start; d_i grows from the
    lane-side wire outward so bends never cross."""
    u = np.array(u, float)
    u = u / np.linalg.norm(u)
    nrm = np.array([-u[1], u[0]])
    info, out, fanw = {}, {}, []
    for i in range(n):
        P = np.array(legs[i][-1][:2], float)
        ln = [np.array(q[:2], float) for q in lanes[i]]
        j = next((m for m in range(1, len(ln)) if np.linalg.norm(ln[m] - ln[0]) > 1e-6), None)
        e = (ln[j] - ln[0]) / np.linalg.norm(ln[j] - ln[0]) if j else u
        sl = np.linalg.norm(ln[j] - ln[0]) if j else 0.0
        cr = u[0] * e[1] - u[1] * e[0]
        if j and abs(cr) > 0.3:
            # P + t u = ln0 + s e
            t_s = np.linalg.solve(np.array([[u[0], -e[0]], [u[1], -e[1]]]), ln[0] - P)
            t, s_ = float(t_s[0]), float(t_s[1])
            if t >= ch and s_ + ch <= sl - 0.01:
                c1 = P + u * (t - ch)
                C = P + u * t
                c2 = C + e * ch
                out[i] = ([(float(c1[0]), float(c1[1])), (float(c2[0]), float(c2[1]))], 1 if s_ > 0 else 0)
                continue
        rel = ln[0] - P
        info[i] = (P, float(np.dot(P, nrm)), float(np.dot(rel, u)), float(np.dot(rel, nrm)))
    dd = {}
    for sgn in (1, -1):
        prev = None
        for i in sorted((j for j in info if info[j][3] * sgn > 0.02), key=lambda j: -sgn * info[j][1]):
            d = 0.0 if prev is None else dd[prev] + max(0.0, 1.5 * PITCH - abs(info[prev][1] - info[i][1])) + 0.15
            dd[i] = d
            prev = i
    for i, (P, l, a, dl) in info.items():
        if abs(dl) <= 0.02:
            out[i] = ([], 0)
            continue
        d = min(dd[i], max(0.0, a - abs(dl) - 0.1))
        p1 = P + u * d
        p2 = p1 + u * abs(dl) + nrm * dl
        out[i] = ([(float(p1[0]), float(p1[1])), (float(p2[0]), float(p2[1]))], 0)
    return out


'''
s=s[:a]+new+s[b:]
s=s.replace('''            if E250 and legsA:
                fA = fan_f(legsA, {i: lanes[k][0] for k, i in enumerate(oa)}, pa_dir, n)
                fB = fan_f(legsB, {i: lanes[k][-1] for k, i in enumerate(oa)}, pb_dir, n)
''','''            if E250 and legsA:
                gA = fan_f(legsA, {i: lanes[k] for k, i in enumerate(oa)}, pa_dir, n)
                gB = fan_f(legsB, {i: lanes[k][::-1] for k, i in enumerate(oa)}, pb_dir, n)
                nl_ = []
                for k, i in enumerate(oa):
                    ln_ = lanes[k]
                    pa_, da_ = gA[i]
                    pb_, db_ = gB[i]
                    nl_.append([(x, y, ln_[0][2]) for x, y in pa_] + ln_[da_:len(ln_) - db_] + [(x, y, ln_[-1][2]) for x, y in pb_[::-1]])
                lanes = nl_
''')
open(p,'w').write(s)
