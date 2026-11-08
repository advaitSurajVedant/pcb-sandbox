p = 'router/fr_keepout/lanes.py'
s = open(p).read()
helper = '''E448 = os.environ.get("PCB_E448", "") == "1"  # E448: at a pooled side each trunk bends through its own pin gap


def _e448_bend(poly, m, T, h):
    """poly with the stretch around its nearest point to m replaced by P_in, T, P_out (T = this trunk's gap mid)."""
    best = None
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            continue
        t = max(0.0, min(1.0, ((m[0] - a[0]) * dx + (m[1] - a[1]) * dy) / L2))
        q = (a[0] + t * dx, a[1] + t * dy)
        dd = math.dist(q, m)
        if best is None or dd < best[0]:
            best = (dd, i, q, (dx, dy))
    if best is None:
        return None, None
    _, i, q, (dx, dy) = best
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    pin, pout = (T[0] - ux * h, T[1] - uy * h), (T[0] + ux * h, T[1] + uy * h)
    # keep poly points before q - h and after q + h (arc length along the polyline)
    def arc_to(j, pt):
        return sum(math.dist(poly[k], poly[k + 1]) for k in range(j)) + math.dist(poly[j], pt)
    sq = arc_to(i, q)
    pre, post = [], []
    acc = 0.0
    for k, pt in enumerate(poly):
        if k > 0:
            acc += math.dist(poly[k - 1], pt)
        if acc < sq - 1.5 * h:
            pre.append(pt)
        elif acc > sq + 1.5 * h:
            post.append(pt)
    if not pre or not post:
        return None, None
    return pre + [pin, T, pout] + post, (pin, T, pout)


'''
s = s.replace('def draw_lanes(d, gs,', helper + 'def draw_lanes(d, gs,', 1)
s = s.replace('''            poly = merge_collinear(offset_poly(pts, o))
            if len(poly) < 2:
                st["short"] += 1
                continue
            net = by_id[cid]["net"]
''', '''            poly = merge_collinear(offset_poly(pts, o))
            if len(poly) < 2:
                st["short"] += 1
                continue
            net = by_id[cid]["net"]
            if E448 and p.get("assign"):
                g448 = st.setdefault("e448", {}).setdefault(p["group"], {"n": n, "need": 0, "bent": 0, "drawn": 0})
                for sk, al in p["assign"].items():
                    slots = []
                    for gk, cnt_ in sorted(al, key=lambda x: (side_mid(grid, x[0])[0] * -uy + side_mid(grid, x[0])[1] * ux)):
                        slots += [(gk, j_, cnt_) for j_ in range(cnt_)]
                    if len(slots) != n:
                        continue
                    gk, j_, cnt_ = slots[k]
                    g448["need"] += 1
                    mid = side_mid(grid, sk)
                    T = side_mid(grid, gk)
                    best_ = min(range(len(poly) - 1), key=lambda i_: math.dist(poly[i_], mid))
                    dx_, dy_ = poly[best_ + 1][0] - poly[best_][0], poly[best_ + 1][1] - poly[best_][1]
                    L_ = math.hypot(dx_, dy_) or 1
                    sh = (j_ - (cnt_ - 1) / 2) * pitch
                    T = (T[0] - dy_ / L_ * sh, T[1] + dx_ / L_ * sh)
                    np_, tri = _e448_bend(poly, mid, T, grid.cell)
                    if np_ is None or ck.violations(list(tri), p["layer"], net) or len(np_) < 2:
                        continue
                    poly = np_
                    g448["bent"] += 1
''', 1)
s = s.replace('''                st["drawn"] += 1
                done_ = True''', '''                st["drawn"] += 1
                if E448 and st.get("e448", {}).get(p["group"]):
                    st["e448"][p["group"]]["drawn"] += 1
                    lanes[-1]["gap"] = True
                done_ = True''', 1)
open(p, 'w').write(s)
