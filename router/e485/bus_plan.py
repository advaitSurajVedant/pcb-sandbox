"""E485: one-layer clock-bus plan (KK0/KK1/KK2), centre pitch >= PITCH, no mid-bus vias.
Centreline = the middle net's own v64 path (our copper, not the designer's), resampled; outer nets are offset
sideways by PITCH (side taken from where the outer nets' own v64 paths lay); pins fan in straight at the two ends.
plan_bus(plan_json, layer, pitch) -> segments (type 'fix'); corridor_table(...) -> per-stretch free width."""
import math

def _chain(segs, start):
    """order segments into a polyline starting at point `start` (nearest chain end)."""
    pts = {}
    for s in segs:
        for q in (tuple(s['a']), tuple(s['b'])):
            pts.setdefault((round(q[0], 3), round(q[1], 3)), []).append(q)
    adj = {}
    for s in segs:
        a = (round(s['a'][0], 3), round(s['a'][1], 3)); b = (round(s['b'][0], 3), round(s['b'][1], 3))
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    ends = [k for k, v in adj.items() if len(v) == 1]
    cur = min(ends, key=lambda e: math.dist(e, start)); out = [cur]; prev = None
    while True:
        nx = [n for n in adj[cur] if n != prev]
        if not nx: break
        prev, cur = cur, nx[0]; out.append(cur)
        if cur in ends and len(out) > 1: break
    return out

def _resample(poly, step):
    out = [poly[0]]
    for a, b in zip(poly, poly[1:]):
        n = max(1, int(math.dist(a, b) // step + 1))
        for i in range(1, n + 1): out.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    return out

def _simplify(poly, tol=0.02):
    out = [poly[0]]
    for i in range(1, len(poly) - 1):
        a, b, c = out[-1], poly[i], poly[i + 1]
        cr = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / max(math.dist(a, c), 1e-9)
        if cr > tol: out.append(b)
    out.append(poly[-1]); return out

def _normals(poly):
    """unit left normal per vertex, scaled by miter factor (capped)."""
    n = len(poly); res = []
    for i in range(n):
        d = []
        if i > 0: d.append(_unit(poly[i - 1], poly[i]))
        if i < n - 1: d.append(_unit(poly[i], poly[i + 1]))
        nl = [(-u[1], u[0]) for u in d]
        sx = sum(v[0] for v in nl); sy = sum(v[1] for v in nl); L = math.hypot(sx, sy)
        if L < 1e-9: res.append((nl[0][0], nl[0][1], 1)); continue
        sx, sy = sx / L, sy / L
        c = sx * nl[0][0] + sy * nl[0][1]
        res.append((sx, sy, min(1 / max(c, 0.5), 2.0)))
    return res

def _unit(a, b):
    L = math.dist(a, b) or 1e-9
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)

def plan_bus(plan, kk, pins, layer, pitch=0.9, step=1.5, fan=3.0, width=0.4):
    """kk = [net0, net1, net2] (net1 = centre). pins = {net: (start_pin, end_pin)} (start side same for all).
    Returns (segments, info)."""
    S = {n: [s for s in plan['segments'] if s['net'] == n and s.get('type') == 'fix'] for n in kk}
    mid = kk[1]
    base = _chain(S[mid], pins[mid][0])
    cen = _simplify(_resample(base, step), 0.02)
    # side of outer nets: sign of cross(centre heading, vector to the outer net's nearest own-path point)
    nrm = _normals(cen)
    off = {mid: 0.0}
    for n in (kk[0], kk[2]):
        pts = _chain(S[n], pins[n][0]); sgn = 0
        for p in pts[::3]:
            j = min(range(len(cen)), key=lambda i: math.dist(cen[i], p))
            dx, dy = p[0] - cen[j][0], p[1] - cen[j][1]
            if math.hypot(dx, dy) < 6: sgn += 1 if dx * nrm[j][0] + dy * nrm[j][1] > 0 else -1
        off[n] = pitch * (1 if sgn > 0 else -1)
    if off[kk[0]] * off[kk[2]] > 0:  # both on one side: force the two outer nets to opposite sides
        off[kk[2]] = -off[kk[0]]
    # trim the lane ends by `fan` mm of arclength so pins fan in
    L = [0.0]
    for a, b in zip(cen, cen[1:]): L.append(L[-1] + math.dist(a, b))
    lo = next(i for i, l in enumerate(L) if l >= fan); hi = len(cen) - 1 - next(i for i, l in enumerate(reversed(L)) if L[-1] - l >= fan)
    segs = []
    info = {'off': off, 'len': round(L[-1], 1), 'cen': cen, 'lo': lo, 'hi': hi, 'lane': {}}
    for n in kk:
        lane = [(cen[i][0] + nrm[i][0] * off[n] * nrm[i][2], cen[i][1] + nrm[i][1] * off[n] * nrm[i][2]) for i in range(lo, hi + 1)]
        full = [tuple(pins[n][0])] + lane + [tuple(pins[n][1])]
        info['lane'][n] = lane
        for a, b in zip(full, full[1:]):
            if math.dist(a, b) > 1e-6: segs.append({'net': n, 'layer': layer, 'w': width, 'a': list(a), 'b': list(b), 'type': 'fix'})
    return segs, info
