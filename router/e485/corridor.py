"""E485 s2: bus corridor search from pins + obstacles only (real pad shapes, board edge, F.Cu keepout).
field(...) -> clearance grid C (mm from the nearest obstacle copper edge, minus the edge extra);
search(...) -> centreline polyline whose every point has C >= half (disk model of the 3-wire bundle);
bundle(...) -> three lanes at +-pitch with chamfered corners and fans to the pins."""
import math, heapq
import numpy as np

H = 0.1  # fine grid step, mm


def pad_dist(X, Y, pad):
    x, y, w, h, ang, shape = pad[:6]
    c, s = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    dx, dy = X - x, Y - y
    u, v = dx * c - dy * s, dx * s + dy * c
    if shape == 1:
        return np.hypot(u, v) - w / 2
    if shape == 2 and abs(w - h) > 1e-6:
        r = min(w, h) / 2; ex = max(w, h) / 2 - r
        if w >= h: return np.hypot(np.maximum(np.abs(u) - ex, 0), v) - r
        return np.hypot(u, np.maximum(np.abs(v) - ex, 0)) - r
    qx, qy = np.abs(u) - w / 2, np.abs(v) - h / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def field(pads, edge, box, layer_mask, skip_nets, keepout=None, edge_extra=0.1, cap=8.0):
    """pads: autopsy pad tuples; skip_nets: set of net ids whose pads are not obstacles (the bus's own).
    box = (x0, x1, y0, y1). Returns (C, x0, y0) with C[j, i] at (x0+i*H, y0+j*H)."""
    x0, x1, y0, y1 = box
    nx, ny = int((x1 - x0) / H) + 1, int((y1 - y0) / H) + 1
    C = np.full((ny, nx), cap, dtype=np.float32)
    for p in pads:
        if p[7] in skip_nets or not (p[6] & layer_mask): continue
        r = max(p[2], p[3]) / 2 * 1.5 + cap
        if p[0] < x0 - r or p[0] > x1 + r or p[1] < y0 - r or p[1] > y1 + r: continue
        i0, i1 = max(0, int((p[0] - r - x0) / H)), min(nx, int((p[0] + r - x0) / H) + 2)
        j0, j1 = max(0, int((p[1] - r - y0) / H)), min(ny, int((p[1] + r - y0) / H) + 2)
        if i0 >= i1 or j0 >= j1: continue
        X, Y = np.meshgrid(x0 + np.arange(i0, i1) * H, y0 + np.arange(j0, j1) * H)
        C[j0:j1, i0:i1] = np.minimum(C[j0:j1, i0:i1], pad_dist(X, Y, p))
    X, Y = np.meshgrid(x0 + np.arange(nx) * H, y0 + np.arange(ny) * H)
    for (a, b) in edge:
        dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
        t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (L or 1), 0, 1)
        d = np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy) - edge_extra
        np.minimum(C, d, out=C)
    if keepout:
        kx0, kx1, ky0, ky1 = keepout
        d = np.hypot(np.maximum(np.maximum(kx0 - X, X - kx1), 0), np.maximum(np.maximum(ky0 - Y, Y - ky1), 0))
        inside = (X >= kx0) & (X <= kx1) & (Y >= ky0) & (Y <= ky1)
        d = np.where(inside, -1.0, d)
        np.minimum(C, d, out=C)
    return C, x0, y0


def at(C, x0, y0, x, y):
    i, j = int(round((x - x0) / H)), int(round((y - y0) / H))
    if 0 <= j < C.shape[0] and 0 <= i < C.shape[1]: return float(C[j, i])
    return -9.0


def clear_line(C, x0, y0, a, b, T):
    n = max(1, int(math.dist(a, b) / 0.05))
    return all(at(C, x0, y0, a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) >= T for k in range(n + 1))


def search(C, x0, y0, src, dst, T, ring=(3.0, 4.5), stride=2, wide=3.0, wpen=3.0, src_ok=None, dst_ok=None):
    """Dijkstra on every `stride` fine cells over cells with C>=T; cost = length*(1+wpen*max(0,wide-C)/wide).
    Sources/targets: cells with C>=T at distance ring[0]..ring[1] from src/dst (the pin-row centres).
    Returns (polyline smoothed by line of sight, best bottleneck clearance seen or None)."""
    ny, nx = C.shape
    S = stride; gx, gy = (nx - 1) // S + 1, (ny - 1) // S + 1
    Cg = C[::S, ::S]
    ok = Cg >= T
    def cell_xy(i, j): return (x0 + i * S * H, y0 + j * S * H)
    def ring_cells(c, f):
        out = []
        i0, j0 = int((c[0] - x0) / (S * H)), int((c[1] - y0) / (S * H)); R = int(ring[1] / (S * H)) + 1
        for j in range(max(0, j0 - R), min(gy, j0 + R + 1)):
            for i in range(max(0, i0 - R), min(gx, i0 + R + 1)):
                if ok[j, i] and ring[0] <= math.dist(cell_xy(i, j), c) <= ring[1] and (f is None or f(cell_xy(i, j))): out.append((i, j))
        return out
    s_cells, t_cells = ring_cells(src, src_ok), set(ring_cells(dst, dst_ok))
    if not s_cells or not t_cells: return None, None
    dist = np.full((gy, gx), 1e18); prev = {}
    pq = []
    for c in s_cells: dist[c[1], c[0]] = 0; heapq.heappush(pq, (0.0, c))
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
    step = S * H; end = None
    while pq:
        d, (i, j) = heapq.heappop(pq)
        if d > dist[j, i]: continue
        if (i, j) in t_cells: end = (i, j); break
        for di, dj in nb:
            a, b = i + di, j + dj
            if not (0 <= a < gx and 0 <= b < gy) or not ok[b, a]: continue
            L = math.hypot(di, dj) * step
            c = min(Cg[j, i], Cg[b, a])
            if abs(di) + abs(dj) > 2 and not (ok[j, a] or ok[b, i]) : pass
            nd = d + L * (1 + wpen * max(0.0, wide - c) / wide)
            if nd < dist[b, a]: dist[b, a] = nd; prev[(a, b)] = (i, j); heapq.heappush(pq, (nd, (a, b)))
    if end is None: return None, None
    path = [end]
    while path[-1] in prev: path.append(prev[path[-1]])
    pts = [cell_xy(*c) for c in reversed(path)]
    # string pulling: keep a vertex only when the straight line to the next fails the clearance test
    out = [pts[0]]; k = 0
    while k < len(pts) - 1:
        m = len(pts) - 1
        while m > k + 1 and not clear_line(C, x0, y0, pts[k], pts[m], T): m -= 1
        out.append(pts[m]); k = m
    return out, None


def bottleneck(C, x0, y0, poly):
    n = 0; m = 1e9
    for a, b in zip(poly, poly[1:]):
        k = max(1, int(math.dist(a, b) / 0.1))
        for t in range(k + 1):
            m = min(m, at(C, x0, y0, a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k))
    return m


def chamfer(poly, d=1.5):
    out = [poly[0]]
    for i in range(1, len(poly) - 1):
        a, b, c = poly[i - 1], poly[i], poly[i + 1]
        la, lc = math.dist(a, b), math.dist(b, c)
        t = min(d, la / 2.5, lc / 2.5)
        out.append((b[0] + (a[0] - b[0]) * t / la, b[1] + (a[1] - b[1]) * t / la))
        out.append((b[0] + (c[0] - b[0]) * t / lc, b[1] + (c[1] - b[1]) * t / lc))
    out.append(poly[-1]); return out


def offset(poly, off):
    """left-normal offset polyline by `off` mm with miter (capped)."""
    n = len(poly); res = []
    for i in range(n):
        d = []
        if i > 0: d.append(_u(poly[i - 1], poly[i]))
        if i < n - 1: d.append(_u(poly[i], poly[i + 1]))
        nl = [(-u[1], u[0]) for u in d]
        sx = sum(v[0] for v in nl); sy = sum(v[1] for v in nl); L = math.hypot(sx, sy)
        sx, sy = sx / L, sy / L
        cc = sx * nl[0][0] + sy * nl[0][1]
        f = min(1 / max(cc, 0.5), 2.0)
        res.append((poly[i][0] + sx * off * f, poly[i][1] + sy * off * f))
    return res


def _u(a, b):
    L = math.dist(a, b) or 1e-9
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


def bundle(cen, kk, pins, layer, pitch=0.9, width=0.4, resample=1.5):
    """cen = centreline from the start ring to the end ring. kk=[n0,n1,n2]; pins[n]=(start_pin,end_pin).
    Outer nets go to the side their start pins lie on; reports whether the end pins agree.
    Returns (segments, info)."""
    cen = chamfer(cen)
    # resample long segments so the miter offset stays close to the centre path
    r = [cen[0]]
    for a, b in zip(cen, cen[1:]):
        n = max(1, int(math.dist(a, b) // resample + 1))
        for i in range(1, n + 1): r.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    cen = r
    def side(pt, i, j):
        u = _u(cen[i], cen[j]); c = cen[i]
        return (pt[0] - c[0]) * (-u[1]) + (pt[1] - c[1]) * u[0]
    s_side = {n: side(pins[n][0], 0, 1) for n in kk}
    e_side = {n: side(pins[n][1], len(cen) - 2, len(cen) - 1) for n in kk}
    order_s = sorted(kk, key=lambda n: s_side[n]); order_e = sorted(kk, key=lambda n: e_side[n])
    off = {order_s[0]: -pitch, order_s[1]: 0.0, order_s[2]: pitch}
    segs = []; lane = {}
    for n in kk:
        ln = offset(cen, off[n]); lane[n] = ln
        full = [tuple(pins[n][0])] + ln + [tuple(pins[n][1])]
        for a, b in zip(full, full[1:]):
            if math.dist(a, b) > 1e-6: segs.append({'net': n, 'layer': layer, 'w': width, 'a': list(a), 'b': list(b), 'type': 'fix'})
    return segs, {'off': off, 'order_start': order_s, 'order_end': order_e, 'twist': order_s != order_e and order_s != order_e[::-1], 'cen': cen, 'lane': lane}
