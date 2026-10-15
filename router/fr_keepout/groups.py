"""Group planner, step 1 (pcb-fpxu): find groups of connections that should travel together.

Pure python (no pcbnew). A connection is a dict {"id", "net", "a": (x, y), "b": (x, y)} in mm.
Two connections of different nets are grouped when
  (end rule)  their start pins are within R and their end pins are within R (either orientation), or
  (line rule) their straight lines run side by side: directions within ANG degrees, perpendicular distance
              <= R, and the overlap along the shorter one >= OVERLAP of its length (and >= MIN_LEN mm).
Groups are joined transitively; groups over max_lanes are split into chunks ordered across the run.
R = reach_pitches x pitch, pitch = track width + clearance.
"""
import math
from collections import defaultdict

ANG = 20.0
OVERLAP = 0.6
MIN_LEN = 2.0


class _UF:
    def __init__(self, n):
        self.p = list(range(n))

    def f(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def _d(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def related(c, d, R):
    """'ends', 'line' or None."""
    ca, cb, da, db = c["a"], c["b"], d["a"], d["b"]
    if (_d(ca, da) <= R and _d(cb, db) <= R) or (_d(ca, db) <= R and _d(cb, da) <= R):
        return "ends"
    lc, ld = _d(ca, cb), _d(da, db)
    if lc < MIN_LEN or ld < MIN_LEN:
        return None
    ux, uy = (cb[0] - ca[0]) / lc, (cb[1] - ca[1]) / lc
    vx, vy = (db[0] - da[0]) / ld, (db[1] - da[1]) / ld
    if abs(ux * vx + uy * vy) < math.cos(math.radians(ANG)):
        return None
    nx, ny = -uy, ux
    o0 = (da[0] - ca[0]) * nx + (da[1] - ca[1]) * ny
    o1 = (db[0] - ca[0]) * nx + (db[1] - ca[1]) * ny
    if max(abs(o0), abs(o1)) > R:
        return None
    t0 = (da[0] - ca[0]) * ux + (da[1] - ca[1]) * uy
    t1 = (db[0] - ca[0]) * ux + (db[1] - ca[1]) * uy
    ov = min(lc, max(t0, t1)) - max(0.0, min(t0, t1))
    if ov >= MIN_LEN and ov >= OVERLAP * min(lc, ld):
        return "line"
    return None


def _cells(c, cell):
    L = _d(c["a"], c["b"])
    k = max(1, int(L / cell) + 1)
    out = set()
    for s in range(k + 1):
        t = s / k
        x = c["a"][0] + t * (c["b"][0] - c["a"][0])
        y = c["a"][1] + t * (c["b"][1] - c["a"][1])
        out.add((int(x // cell), int(y // cell)))
    return out


def find_groups(conns, pitch, reach_pitches=4.0, max_lanes=24, strict=False):
    """Return groups sorted by size: {"conns": [ids], "nets": [...], "dir": (ux, uy), "kind": [...]}."""
    R = reach_pitches * pitch
    n = len(conns)
    cell = max(2 * R, 1e-6)
    buckets = defaultdict(set)
    for i, c in enumerate(conns):
        for key in _cells(c, cell):
            buckets[key].add(i)
    # seed clustering (no chaining): longest first; a group is the seed plus unassigned connections
    # related to the seed (and, if strict, to every member already taken).
    nb = defaultdict(set)
    for i, c in enumerate(conns):
        cand = set()
        for (gx, gy) in _cells(c, cell):
            for ax in (gx - 1, gx, gx + 1):
                for ay in (gy - 1, gy, gy + 1):
                    cand |= buckets.get((ax, ay), set())
        for j in cand:
            if j != i and conns[i]["net"] != conns[j]["net"] and j not in nb[i]:
                if related(c, conns[j], R):
                    nb[i].add(j)
                    nb[j].add(i)
    order = sorted(range(n), key=lambda i: -_d(conns[i]["a"], conns[i]["b"]))
    taken = set()
    comp = {}
    for s_ in order:
        if s_ in taken:
            continue
        mem = [s_]
        taken.add(s_)
        for j in sorted(nb[s_], key=lambda j: -_d(conns[j]["a"], conns[j]["b"])):
            if j in taken:
                continue
            if strict and not all(m in nb[j] or conns[m]["net"] == conns[j]["net"] for m in mem):
                continue
            mem.append(j)
            taken.add(j)
        comp[s_] = mem
    out = []
    for members in comp.values():
        if len(members) < 2 or len({conns[i]["net"] for i in members}) < 2:
            continue
        sx = sy = 0.0
        ref = None
        for i in members:
            c = conns[i]
            vx, vy = c["b"][0] - c["a"][0], c["b"][1] - c["a"][1]
            if ref is None:
                ref = (vx, vy)
            if vx * ref[0] + vy * ref[1] < 0:
                vx, vy = -vx, -vy
            sx += vx
            sy += vy
        L = math.hypot(sx, sy) or 1.0
        ux, uy = sx / L, sy / L
        nx, ny = -uy, ux

        def off(i):
            c = conns[i]
            return ((c["a"][0] + c["b"][0]) / 2) * nx + ((c["a"][1] + c["b"][1]) / 2) * ny
        members.sort(key=off)
        for s in range(0, len(members), max_lanes):
            chunk = members[s:s + max_lanes]
            if len({conns[i]["net"] for i in chunk}) < 2:
                continue
            out.append({"conns": [conns[i]["id"] for i in chunk],
                        "nets": sorted({conns[i]["net"] for i in chunk}),
                        "dir": (ux, uy)})
    out.sort(key=lambda g: -len(g["conns"]))
    return out
