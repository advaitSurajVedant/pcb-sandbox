"""E344: fan-out windows. One sample per bus-wire end: a window in front of its pin, turned so +u points out of the pin row.
Pure numpy (no pcbnew). Window: u in [-U0, U1] (out of the row), v in [-V, V] (along the row), cell G mm.
Channels (C=6): 0 own-net pads, 1 other-net pads, 2 keep-outs (other-net vias and tracks already on the input), 3 board edge band,
4 neighbour bus pads (other bus wires' pins), 5 lane target (a mark on the last column at the planned lateral position).
Label: K resampled points of the designer's path in window coordinates (mm), plus the exit point (the last one)."""
import math
import numpy as np

G = 0.05
U0, U1, V = 0.5, 3.0, 1.5
H, W = int(2 * V / G), int((U0 + U1) / G)       # rows = v, cols = u
K = 16
CLR = 0.15                                        # pad check clearance (mm)
C = 6


def cell_xy():
    """window coordinates (u, v) of every cell centre, shape (H, W, 2)"""
    u = -U0 + (np.arange(W) + 0.5) * G
    v = -V + (np.arange(H) + 0.5) * G
    return np.stack(np.meshgrid(u, v), -1)


def pad_dist(pad, pts):
    """distance (mm, 0 inside) from points (n,2) world coordinates to the pad's true shape: rect, circle, oval, roundrect."""
    x, y, w, h, ang, shape = pad[0], pad[1], pad[2], pad[3], pad[4], pad[5]
    a = math.radians(-ang)
    c, s = math.cos(a), math.sin(a)
    dx, dy = pts[:, 0] - x, pts[:, 1] - y
    lx, ly = np.abs(dx * c + dy * s), np.abs(-dx * s + dy * c)
    hw, hh = w / 2, h / 2
    if shape in (1, 2):                            # circle / oval: capsule around the long axis
        r = min(hw, hh)
        ex, ey = max(hw - r, 0.0), max(hh - r, 0.0)
        return np.maximum(np.hypot(np.maximum(lx - ex, 0), np.maximum(ly - ey, 0)) - r, 0.0)
    if shape == 3:                                 # roundrect: corner radius 0.25 of the short side
        r = 0.25 * min(w, h)
        return np.maximum(np.hypot(np.maximum(lx - (hw - r), 0), np.maximum(ly - (hh - r), 0)) - r, 0.0)
    return np.hypot(np.maximum(lx - hw, 0), np.maximum(ly - hh, 0))


def to_world(org, nu, pts):
    """window (u, v) -> world. nu = unit outward vector; v = nu turned +90 degrees."""
    nv = (-nu[1], nu[0])
    pts = np.asarray(pts, float).reshape(-1, 2)
    return np.stack([org[0] + pts[:, 0] * nu[0] + pts[:, 1] * nv[0], org[1] + pts[:, 0] * nu[1] + pts[:, 1] * nv[1]], 1)


def to_win(org, nu, pts):
    nv = (-nu[1], nu[0])
    pts = np.asarray(pts, float).reshape(-1, 2) - np.array(org)
    return np.stack([pts[:, 0] * nu[0] + pts[:, 1] * nu[1], pts[:, 0] * nv[0] + pts[:, 1] * nv[1]], 1)


def seg_dist(pts, a, b):
    ab = np.array(b) - np.array(a)
    L2 = max(float(ab @ ab), 1e-12)
    t = np.clip(((pts - np.array(a)) @ ab) / L2, 0, 1)
    p = np.array(a) + t[:, None] * ab
    return np.hypot(pts[:, 0] - p[:, 0], pts[:, 1] - p[:, 1])


def edge_dist(edges, pts):
    d = np.full(len(pts), 1e9)
    for e in edges:
        for i in range(0, len(e) - 3, 2):
            d = np.minimum(d, seg_dist(pts, (e[i], e[i + 1]), (e[i + 2], e[i + 3])))
    return d


def resample(P, k=K):
    """polyline (n,2) -> k points at equal arc length"""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] < 1e-9:
        return np.repeat(P[:1], k, 0)
    t = np.linspace(0, d[-1], k)
    return np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)


def densify(P, step=0.05):
    P = np.asarray(P, float)
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.hypot(*(b - a)) / step))
        out += [a + (b - a) * q / n for q in range(1, n + 1)]
    return np.array(out)


def passes(P, width, other_pads, org, nu, clr=CLR):
    """the pad check: the path (window coordinates) with its width keeps clr from the true shape of every other-net pad."""
    if not len(other_pads):
        return True
    pts = to_world(org, nu, densify(P))
    for pd in other_pads:
        if math.hypot(pd[0] - org[0], pd[1] - org[1]) > 6 + max(pd[2], pd[3]):
            continue
        if pad_dist(pd, pts).min() < width / 2 + clr - 0.001:
            return False
    return True


def close(P, Q, tol=0.2):
    """symmetric: every point of one path within tol of the other"""
    A, B = densify(P), densify(Q)
    def one(X, Y):
        return max(min(np.hypot(*(Y - x).T)) for x in X[::2])
    return max(one(A, B), one(B, A)) <= tol


def rule_path(width, other_pads, org, nu, target_v, clr=CLR):
    """plain rule: straight out of the pad until clear of the other pads in the pin row, then 45 degrees to the lane, then straight."""
    pts = to_world(org, nu, np.stack([np.linspace(0, U1, 61), np.zeros(61)], 1))
    clear = 0.0
    for pd in other_pads:
        if math.hypot(pd[0] - org[0], pd[1] - org[1]) > 4:
            continue
        # the pad is in the row when it sits beside the pin (within 1 pad length of the row line), clear = its far edge
        q = to_win(org, nu, [(pd[0], pd[1])])[0]
        ext = max(pd[2], pd[3]) / 2
        if q[0] - ext < 0.3 and abs(q[1]) < V:
            clear = max(clear, q[0] + ext + clr + width / 2)
    clear = min(clear, U1 - 0.2)
    run = abs(target_v)
    pts = [(0.0, 0.0), (clear, 0.0), (clear + run, target_v), (U1, target_v)]
    if clear + run > U1:
        pts = [(0.0, 0.0), (clear, 0.0), (U1, math.copysign(max(U1 - clear, 0), target_v))]
    return np.array(pts)


def rasterize(pads_own, pads_other, pads_nb, keep_pts, edges, org, nu, target_v):
    """(C, H, W) float32 channels"""
    xy = cell_xy().reshape(-1, 2)
    wp = to_world(org, nu, xy)
    ch = np.zeros((C, H, W), np.float32)
    def pads(lst, k):
        for pd in lst:
            if math.hypot(pd[0] - org[0], pd[1] - org[1]) > 4.5 + max(pd[2], pd[3]):
                continue
            ch[k] = np.maximum(ch[k], (pad_dist(pd, wp) <= 0.0).reshape(H, W))
    pads(pads_own, 0); pads(pads_other, 1); pads(pads_nb, 4)
    for (x, y, r) in keep_pts:
        if math.hypot(x - org[0], y - org[1]) < 5:
            ch[2] = np.maximum(ch[2], (np.hypot(wp[:, 0] - x, wp[:, 1] - y) <= r).reshape(H, W))
    if edges:
        ch[3] = (edge_dist(edges, wp) <= 0.3).reshape(H, W)
    j = W - 1
    i = int(np.clip((target_v + V) / G, 0, H - 1))
    ch[5, max(i - 1, 0):i + 2, j - 1:j + 1] = 1.0
    return ch
