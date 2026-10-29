"""E209 step 5: a wire's own end leg, pad -> its slot in the rigid ribbon. Small 8-direction A* on a 0.1 mm window.
Run with /usr/bin/python3. Obstacles: other-net pads (boxes), edge, holes, wires already laid (ACC)."""
import heapq
import math

import numpy as np

H = 0.05
WHY = [""]
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
STEP = [1.0, math.sqrt(2)] * 4


def _mark_seg(m, x0, y0, a, b, rad):
    nx, ny = m.shape
    i0, i1 = max(int((min(a[0], b[0]) - rad - x0) / H), 0), min(int((max(a[0], b[0]) + rad - x0) / H) + 2, nx)
    j0, j1 = max(int((min(a[1], b[1]) - rad - y0) / H), 0), min(int((max(a[1], b[1]) + rad - y0) / H) + 2, ny)
    if i0 >= i1 or j0 >= j1:
        return
    X, Y = np.meshgrid(x0 + np.arange(i0, i1) * H, y0 + np.arange(j0, j1) * H, indexing="ij")
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = np.zeros_like(X) if L2 < 1e-12 else np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / L2, 0, 1)
    m[i0:i1, j0:j1] |= (X - (a[0] + t * dx)) ** 2 + (Y - (a[1] + t * dy)) ** 2 < rad * rad


def leg(field, acc, layer, net, p0, p1, w, clr, edge_clr, margin=2.5):
    """-> [p0, ..., p1] (mm) on `layer` or None. acc: list of (layer, a, b, half_w, netname)."""
    x0 = min(p0[0], p1[0]) - margin
    y0 = min(p0[1], p1[1]) - margin
    nx = int((abs(p0[0] - p1[0]) + 2 * margin) / H) + 2
    ny = int((abs(p0[1] - p1[1]) + 2 * margin) / H) + 2
    if nx * ny > 900000:
        WHY[0] = "big"
        return None
    m = np.zeros((nx, ny), bool)
    q = w / 2 + clr
    for (bx0, by0, bx1, by1, nm) in field.pads[layer]:
        if nm == net:
            continue
        i0, i1 = max(int((bx0 - q - x0) / H), 0), min(int((bx1 + q - x0) / H) + 2, nx)
        j0, j1 = max(int((by0 - q - y0) / H), 0), min(int((by1 + q - y0) / H) + 2, ny)
        if i0 < i1 and j0 < j1:
            m[i0:i1, j0:j1] = True
    for a in field.edge_segs:
        _mark_seg(m, x0, y0, a[:2], a[2:], w / 2 + edge_clr)
    for (ly, a, b, hw, nm) in acc:
        if ly == layer and nm != net:
            _mark_seg(m, x0, y0, a, b, w / 2 + hw + clr)
    s = (int(round((p0[0] - x0) / H)), int(round((p0[1] - y0) / H)))
    g = (int(round((p1[0] - x0) / H)), int(round((p1[1] - y0) / H)))
    for c_ in (s, g):   # the end points themselves are legal (checked afterwards by the exact test)
        m[max(c_[0] - 1, 0):c_[0] + 2, max(c_[1] - 1, 0):c_[1] + 2] &= False
    WHY[0] = "no path"
    best = {}
    heap = []
    cnt = 0
    for d in range(8):
        best[(s[0], s[1], d)] = (0.0, None)
        heapq.heappush(heap, (max(abs(s[0] - g[0]), abs(s[1] - g[1])) * 1.1, cnt, (s[0], s[1], d)))
        cnt += 1
    pops = 0
    done = None
    while heap:
        f, _, st = heapq.heappop(heap)
        gc = best[st][0]
        i, j, d = st
        pops += 1
        if pops > 150000:
            WHY[0] = "pops"
            return None
        if (i, j) == g:
            done = st
            break
        for nd in (d, (d + 1) % 8, (d - 1) % 8, (d + 2) % 8, (d - 2) % 8):
            di, dj = DIRS[nd]
            ni, nj = i + di, j + dj
            if not (0 <= ni < nx and 0 <= nj < ny) or m[ni, nj]:
                continue
            if di and dj and (m[i + di, j] or m[i, j + dj]):
                continue
            ng = gc + STEP[nd] + (0.0 if nd == d else (0.8 if (nd - d) % 8 in (1, 7) else 3.0))
            ns = (ni, nj, nd)
            if ns not in best or ng < best[ns][0]:
                best[ns] = (ng, st)
                heapq.heappush(heap, (ng + 1.1 * max(abs(ni - g[0]), abs(nj - g[1])), cnt, ns))
                cnt += 1
    if done is None:
        return None
    path = []
    st = done
    while st is not None:
        path.append((x0 + st[0] * H, y0 + st[1] * H))
        st = best[st][1]
    path.reverse()

    def free(a, b):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(int(L / (H * 0.5)), 1)
        for t in range(k + 1):
            i = int(round((a[0] + (b[0] - a[0]) * t / k - x0) / H))
            j = int(round((a[1] + (b[1] - a[1]) * t / k - y0) / H))
            if m[i, j]:
                return False
        return True
    out = [path[0]]
    k = 0
    while k < len(path) - 1:
        nxt = k + 1
        for q_ in range(len(path) - 1, k + 1, -1):
            if free(path[k], path[q_]):
                nxt = q_
                break
        out.append(path[nxt])
        k = nxt
    out[0], out[-1] = tuple(p0), tuple(p1)
    return out
