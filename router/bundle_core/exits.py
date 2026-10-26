"""E118 (default off, PCB_E118=1): a fine-step legal exit from a pad the coarse lattice seals.
exit_route(ck, ix, d, c, layers) -> (runs, vias, kind) or None, with runs = [(layer, poly)], vias = [point].
The pad's coarse region (stub lattice, step w+c) is flooded; under SEALED cells means sealed. A fine A* (step FINE,
8 directions, same point rules as stubs._pt_ok) from the pad centre finds, in order of path length, end points E
within MAXLEN of the pad whose coarse region is open (>= SEALED cells), keeps an exit of <= 3 segments that passes
ck.violations, then the normal coarse stub runs from E to the other end. Kinds: 'same' (pad's layer, normal width),
'via' (the exit ends at a via that fits, the rest on the other layer). 'narrow' is tried only if the board allows a
width below the net class (min_track_width < class width); 'other_layer' only for a through-hole pad."""
import heapq
import json
import math
import os

from router.fr_keepout import lanes as L
from router.fr_keepout.lanes import merge_collinear
from . import stubs

STATS = {}
ON = os.environ.get("PCB_E118", "0") == "1"
FINE = 0.05
MAXLEN = float(os.environ.get("PCB_E118_MAXLEN", "3.0"))  # spec: 3 mm
MAXSEG = int(os.environ.get("PCB_E118_MAXSEG", "3"))
SEALED = 100
TRIES = 6
SQ2 = math.sqrt(2)
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def region(ck, ix, layer, net, P, exempt, step, cap=SEALED):
    """Number of coarse lattice cells reachable from P (stops at cap)."""
    seen = {(0, 0)}
    fr = [(0, 0)]
    pos = lambda k: (P[0] + k[0] * step, P[1] + k[1] * step)
    okc = {}

    def ok(k):
        v = okc.get(k)
        if v is None:
            v = okc[k] = stubs._pt_ok(ck, ix, pos(k), layer, net, exempt)
        return v

    while fr and len(seen) < cap:
        nf = []
        for k in fr:
            for dx, dy in DIRS:
                nk = (k[0] + dx, k[1] + dy)
                if nk not in seen and ok(nk):
                    seen.add(nk)
                    nf.append(nk)
        fr = nf
    return len(seen)


def _ok_cp(ck, ix, p, layer, net, exempt, cp):
    if cp is None:
        return stubs._pt_ok(ck, ix, p, layer, net, exempt)
    old, ck.cp = ck.cp, cp
    try:
        return stubs._pt_ok(ck, ix, p, layer, net, exempt)
    finally:
        ck.cp = old


def _viol_cp(ck, path, layer, net, exempt, cp):
    if cp is None:
        return ck.violations(path, layer, net, exempt=exempt)
    old, ck.cp = ck.cp, cp
    try:
        return ck.violations(path, layer, net, exempt=exempt)
    finally:
        ck.cp = old


def fine_goals(ck, ix, layer, net, P, exempt, cs, want_via=None, maxgoal=TRIES, cp_exit=None):
    """Yield (path, E) for fine-lattice end points with an open coarse region (or, with want_via, a via that fits and an
    open region on the other layer), nearest first. path = merged polyline P..E that passes ck.violations."""
    pos = lambda k: (P[0] + k[0] * FINE, P[1] + k[1] * FINE)
    okc = {}

    def ok(k):
        v = okc.get(k)
        if v is None:
            v = okc[k] = math.dist(pos(k), P) <= MAXLEN and _ok_cp(ck, ix, pos(k), layer, net, exempt, cp_exit)
        return v

    g = {(0, 0): 0.0}
    prev = {}
    pq = [(0.0, (0, 0))]
    tested = 0
    n = 0
    stride = max(1, int(round(cs / 4 / FINE)))  # test every ~cs/4 of lattice
    seen_e = []
    while pq and tested < maxgoal and n < 60000:
        gc, k = heapq.heappop(pq)
        if gc > g.get(k, 1e18):
            continue
        n += 1
        if k != (0, 0) and k[0] % stride == 0 and k[1] % stride == 0 and all(math.dist(pos(k), e) > cs / 2 for e in seen_e):
            E = pos(k)
            good = False
            if want_via is None:
                good = region(ck, ix, layer, net, E, exempt, cs) >= SEALED
            else:
                other = "B.Cu" if layer == "F.Cu" else "F.Cu"
                good = (stubs._via_ok(ck, ix, E, net, want_via)
                        and region(ck, ix, other, net, E, exempt, cs) >= SEALED)
            STATS["cand"] = STATS.get("cand", 0) + 1
            if good:
                STATS["open"] = STATS.get("open", 0) + 1
                seq = [k]
                while seq[-1] in prev:
                    seq.append(prev[seq[-1]])
                path = merge_collinear([P] + [pos(c) for c in seq[::-1][1:]])
                STATS["segs"] = max(STATS.get("segs_min", 99), 0) and 0
                STATS["segs_min"] = min(STATS.get("segs_min", 99), len(path) - 1)
                if len(path) - 1 <= MAXSEG and _viol_cp(ck, path, layer, net, exempt, cp_exit) == 0:
                    seen_e.append(E)
                    tested += 1
                    yield path, E
        for dx, dy in DIRS:
            nk = (k[0] + dx, k[1] + dy)
            cost = gc + FINE * (SQ2 if dx and dy else 1.0)
            if cost >= g.get(nk, 1e18) or not ok(nk):
                continue
            g[nk] = cost
            prev[nk] = k
            heapq.heappush(pq, (cost, nk))


def _log(c, rec):
    f = os.environ.get("PCB_E118_LOG")
    if f:
        with open(f, "a") as fh:
            fh.write(json.dumps(dict(rec, net=c["net"], conn=c["id"])) + "\n")


def exit_route(ck, ix, d, c, layers, max_exp=12000):
    a, b = c["a"], c["b"]
    net = c["net"]
    cs = ck.w + ck.c
    ex = (a, b)
    rec = {"tried": []}
    for layer in layers:
        if not (L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer)):
            continue
        reg = {id(p): region(ck, ix, layer, net, p, ex, cs) for p in (a, b)}
        sealed = [p for p in (a, b) if reg[id(p)] < SEALED]
        rec["sealed_cells"] = [reg[id(a)], reg[id(b)]]
        if not sealed:
            continue
        P = sealed[0]
        O = b if P is a else a
        # (1) pad's layer, normal width and clearances; (2) the exit only at the rule clearance to foreign pads (the
        # class width is already the board's minimum track width, so there is no narrower width to try)
        for mode, cpx in (("same", None), ("tight", ck.c)):
            for path, E in fine_goals(ck, ix, layer, net, P, ex, cs, cp_exit=cpx):
                poly = stubs.stub(ck, ix, layer, net, E, O, ex, step=cs, max_exp=max_exp)
                if poly and len(poly) >= 2:
                    full = merge_collinear(path + poly[1:])
                    rec.update(kind=mode, exit_mm=round(sum(math.dist(x, y) for x, y in zip(path, path[1:])), 3),
                               exit_segs=len(path) - 1)
                    _log(c, rec)
                    return [(layer, full)], [], mode
                rec["tried"].append(mode + "_stub_fail")
        # (4) via at the end of the exit, the rest on the other layer
        if d.get("via"):
            other = "B.Cu" if layer == "F.Cu" else "F.Cu"
            for mode, cpx in (("via", None), ("tight_via", ck.c)):
                for path, E in fine_goals(ck, ix, layer, net, P, ex, cs, want_via=d["via"], cp_exit=cpx):
                    res = stubs.route2(ck, ix, net, E, O, d["via"], step=cs, max_exp=max_exp * 4, start_layers=(other,))
                    if res:
                        runs2, vs2 = res
                        rec.update(kind=mode, exit_mm=round(sum(math.dist(x, y) for x, y in zip(path, path[1:])), 3),
                                   exit_segs=len(path) - 1)
                        _log(c, rec)
                        return [(layer, path)] + list(runs2), [E] + list(vs2), mode
                    rec["tried"].append(mode + "_stub_fail")
    rec["kind"] = "none"
    rec["stats"] = dict(STATS)
    _log(c, rec)
    return None
