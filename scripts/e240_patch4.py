p = "router/core/spine.py"
L = open(p).read().split("\n")
a = next(i for i, l in enumerate(L) if l.startswith("            for pa_dir in cand_a:"))
b = next(i for i, l in enumerate(L) if l.startswith("            if pts is not None:") and i > a)
new = '''            cr_ = lambda t, e, c: t[0] * (e[1] - c[1]) - t[1] * (e[0] - c[0])   # noqa: E731
            for pa_dir in cand_a:
                for pb_dir in cand_b:
                    oa_ = sorted(range(n), key=lambda i: cr_(np.array(pa_dir), ea[i], ca))
                    ob2_ = sorted(range(n), key=lambda i: cr_(-np.array(pb_dir), eb[i], cb))
                    ta = tb = None
                    for fx in TAPER_F:
                        La = ESC + max(spread - hw + W / 2, 0.0) * fx + 0.3
                        r_ = taper_layers(D, ca, ea, np.array(pa_dir), La, oa_, x0, y0, nx, ny)
                        if set(r_).intersection(sl):
                            ta = (La, [li for li in r_ if li in sl])
                            break
                    for fx in TAPER_F:
                        Lb = ESC + max(spread - hw + W / 2, 0.0) * fx + 0.3
                        r_ = taper_layers(D, cb, eb, np.array(pb_dir), Lb, ob2_[::-1], x0, y0, nx, ny)
                        if set(r_).intersection(gl):
                            tb = (Lb, [li for li in r_ if li in gl])
                            break
                    if ta is None or tb is None:
                        why = "taper blocked"
                        continue
                    sa = (ca[0] + pa_dir[0] * ta[0], ca[1] + pa_dir[1] * ta[0])
                    sb = (cb[0] + pb_dir[0] * tb[0], cb[1] + pb_dir[1] * tb[0])
                    q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, ta[1], tb[1], [], [(sa, pa_dir), (sb, pb_dir)])
                    if q is not None:
                        L_ = (0 if oa_ == ob2_ else 1000.0) + sum(math.dist(u[:2], v[:2]) for u, v in zip(q, q[1:])) + VIA_COST * sum(u[2] != v[2] for u, v in zip(q, q[1:]))
                        if L_ < bestlen:
                            bestlen, pts, why, bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0])
                    elif pts is None:
                        why = w_
            if pts is not None:
                pa_dir, pb_dir, La_, Lb_ = bd_'''.split("\n")
L[a:b + 2] = new
s = "\n".join(L)
s = s.replace("            tpts = _trim(pts, la - ESC, la - ESC)\n", "            tpts = pts\n", 1)
fn = '''def taper_layers(D, c, es, dirv, Lg, order, x0, y0, nx, ny):
    """E240: layers (0/1) on which every pin's wire can go pin -> ESC straight out -> its ribbon entry lane (ribbon entry Lg from c
    along dirv), with room (W/2 + CLR) on the exact obstacle field D"""
    n = len(es)
    nrm = np.array([-dirv[1], dirv[0]])
    ok = []

    def clear(li, u, v):
        m = max(int(np.linalg.norm(v - u) / 0.05), 1)
        for q in range(m + 1):
            x, y = u + (v - u) * q / m
            ii, jj = int(round((x - x0) / RES)), int(round((y - y0) / RES))
            if not (0 <= ii < nx and 0 <= jj < ny) or D[li][ii, jj] < W / 2 + CLR - 0.01:
                return False
        return True
    for li in (0, 1):
        good = True
        for k, i in enumerate(order):
            e = np.array(es[i])
            p1 = e + dirv * ESC
            p2 = np.array(c) + dirv * Lg + nrm * (k - (n - 1) / 2) * PITCH
            if not (clear(li, p1, p2) and clear(li, e + dirv * 0.6, p1)):
                good = False
                break
        if good:
            ok.append(li)
    return ok


'''
s = s.replace("def run(inp, planf, out):", fn + "def run(inp, planf, out):", 1)
s = s.replace("CHECK = True\n", "CHECK = True\nTAPER_F = (1.0, 1.4, 1.9, 2.6)   # taper length factors tried (45 degrees = 1.0)\n", 1)
open(p, "w").write(s)
