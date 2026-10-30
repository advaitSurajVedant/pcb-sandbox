import re
p='router/core/spine.py'
s=open(p).read()
# 1. _ends with stagger
s=s.replace('''def _ends(pa, pb, pa_dir, pb_dir, ESC, ln, legsA, legsB, i):''','''E250 = os.environ.get("PCB_E250") == "1"   # E250 (default off): staggered 45-degree fan from leg end onto the lane (arm F)


def fan_f(legs, lane_pt, u, n):
    """E250 arm F: wire i goes straight on along u for d_i from its leg end, then 45 degrees onto its lane point;
    d_i grows from the lane-side wire outward so bends never cross. -> {i: [xy, xy]} (empty list = no bend)"""
    u = np.array(u, float)
    u = u / np.linalg.norm(u)
    nrm = np.array([-u[1], u[0]])
    info = {}
    for i in range(n):
        P = np.array(legs[i][-1][:2], float)
        rel = np.array(lane_pt[i][:2], float) - P
        info[i] = (P, float(np.dot(P, nrm)), float(np.dot(rel, u)), float(np.dot(rel, nrm)))
    dd = {}
    for sgn in (1, -1):
        prev = None
        for i in sorted((j for j in info if info[j][3] * sgn > 0.02), key=lambda j: -sgn * info[j][1]):
            if prev is None:
                d = 0.0
            else:
                gap = abs(info[prev][1] - info[i][1])
                d = dd[prev] + max(0.0, 1.5 * PITCH - gap) + 0.15
            dd[i] = d
            prev = i
    out = {}
    for i, (P, l, a, dl) in info.items():
        if abs(dl) <= 0.02:
            out[i] = []
            continue
        d = min(dd[i], max(0.0, a - abs(dl) - 0.1))
        p1 = P + u * d
        p2 = p1 + u * abs(dl) + nrm * dl
        out[i] = [(float(p1[0]), float(p1[1])), (float(p2[0]), float(p2[1]))]
    return out


def _ends(pa, pb, pa_dir, pb_dir, ESC, ln, legsA, legsB, i, stA=None, stB=None):''')
s=s.replace('''    return [(x, y, la) for x, y in legsA[i]] + list(ln) + [(x, y, lb) for x, y in legsB[i][::-1]]''','''    fa = [(x, y, la) for x, y in (stA or {}).get(i, [])]
    fb = [(x, y, lb) for x, y in (stB or {}).get(i, [])]
    return [(x, y, la) for x, y in legsA[i]] + fa + list(ln) + fb[::-1] + [(x, y, lb) for x, y in legsB[i][::-1]]''')
# 2. stub length for F
s=s.replace('''                        if E248:   # E248: the stub from the leg end to the lane start is long enough''','''                        if E250:   # E250 arm F: stub long enough for the staggered 45-degree fan
                            stA = _stubF(legsA, ca, pa_dir, oa_, res_["A"][2], n)
                            stB = _stubF(legsB, cb, -np.array(pb_dir), ob2_, res_["B"][2], n)
                        elif E248:   # E248: the stub from the leg end to the lane start is long enough''')
s=s.replace('''def _ends(pa''','''def _stubF(legs, c, t, order, sh, n):
    """E250: leg end -> lane start length for arm F: last bend d_i + |move| (+margin); cap 25 mm"""
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    offs = [float(np.dot(np.array(legs[i][-1][:2]) - np.array(c), nrm)) for i in order]
    tg = [sh + (k - (n - 1) / 2) * PITCH for k in range(n)]
    mv = [tg[k] - offs[k] for k in range(n)]
    L = 0.0
    for sgn in (1, -1):
        ks = sorted((k for k in range(n) if mv[k] * sgn > 0.02), key=lambda k: -sgn * offs[k])
        d = None
        for k in ks:
            d = 0.0 if d is None else d + max(0.0, 1.5 * PITCH - abs(offs[k] - offs[prevk])) + 0.15
            prevk = k
            L = max(L, d + abs(mv[k]))
    return min(max(1.2, L + 0.5), 25.0)


def _ends(pa''',1)
# 3. use stagger at the dl construction and final
s=s.replace('''            dl = []
            for lane_k, i in enumerate(oa):
                ln = lanes[lane_k]
                dl.append(_ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i))''','''            dl = []
            fA = fB = None
            if E250 and legsA:
                fA = fan_f(legsA, {i: lanes[k][0] for k, i in enumerate(oa)}, pa_dir, n)
                fB = fan_f(legsB, {i: lanes[k][-1] for k, i in enumerate(oa)}, pb_dir, n)
            for lane_k, i in enumerate(oa):
                ln = lanes[lane_k]
                dl.append(_ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i, fA, fB))''')
s=s.replace('''            w["dpts"] = [list(q) for q in _ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i)]''','''            w["dpts"] = [list(q) for q in _ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i, fA, fB)]''')
s=s.replace('''            w["lane_idx"] = [len(legsA[i]) if legsA else 2, len(w["dpts"]) - (len(legsB[i]) if legsB else 2)]''','''            w["lane_idx"] = [len(legsA[i]) + len((fA or {}).get(i, [])) if legsA else 2, len(w["dpts"]) - (len(legsB[i]) + len((fB or {}).get(i, [])) if legsB else 2)]''')
open(p,'w').write(s)
