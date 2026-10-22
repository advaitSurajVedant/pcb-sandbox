"""Tidiness metrics m1..m7 of a routed board (task pcb-7rus, tidy-small PART 1). Informational numbers: they decide
nothing by themselves. Boards are read with eval.structure.read_board (wires, vias, pad_list are imported, not copied).
Units mm. The driver is scripts/tidy_step1.py."""
from __future__ import annotations

import math
from collections import defaultdict

ANG = 5.0       # degrees: "parallel" and "on axis"
BEND = 30.0     # degrees: a counted direction change
BAND = 3.0      # side by side: centre distance <= BAND * (width + clearance)
CELL = 2.0


def _ang(s):
    return math.degrees(math.atan2(s[3] - s[1], s[2] - s[0])) % 180.0


def _len(s):
    return math.hypot(s[2] - s[0], s[3] - s[1])


def _dang(a, b):
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def _mst_manhattan(pts):
    if len(pts) < 2:
        return 0.0
    d = {i: abs(pts[i][0] - pts[0][0]) + abs(pts[i][1] - pts[0][1]) for i in range(1, len(pts))}
    tot = 0.0
    while d:
        j = min(d, key=d.get)
        tot += d.pop(j)
        for i in d:
            d[i] = min(d[i], abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1]))
    return tot


def _cells(w):
    for gx in range(int((min(w[0], w[2]) - CELL) // CELL), int((max(w[0], w[2]) + CELL) // CELL) + 1):
        for gy in range(int((min(w[1], w[3]) - CELL) // CELL), int((max(w[1], w[3]) + CELL) // CELL) + 1):
            yield gx, gy


def _beside(wires, c):
    """{segment index: covered length}, {segment index: other nets beside it with >= 1 mm of overlap}."""
    grid = defaultdict(list)
    for i, w in enumerate(wires):
        if _len(w) > 1e-6:
            for g in _cells(w):
                grid[(w[5],) + g].append(i)
    cover, nets = {}, {}
    for i, a in enumerate(wires):
        la = _len(a)
        if la <= 1e-6:
            continue
        ax, ay = (a[2] - a[0]) / la, (a[3] - a[1]) / la
        cand = set()
        for g in _cells(a):
            cand.update(grid.get((a[5],) + g, ()))
        ivs, per = [], defaultdict(float)
        for j in cand:
            b = wires[j]
            if j == i or b[6] == a[6] or _dang(_ang(a), _ang(b)) > ANG:
                continue
            lim = BAND * ((a[4] + b[4]) / 2 + c)
            t1, n1 = (b[0] - a[0]) * ax + (b[1] - a[1]) * ay, -(b[0] - a[0]) * ay + (b[1] - a[1]) * ax
            t2, n2 = (b[2] - a[0]) * ax + (b[3] - a[1]) * ay, -(b[2] - a[0]) * ay + (b[3] - a[1]) * ax
            lo, hi = max(0.0, min(t1, t2)), min(la, max(t1, t2))
            if hi <= lo:
                continue
            mid = (lo + hi) / 2
            n = n1 if abs(t2 - t1) < 1e-9 else n1 + (n2 - n1) * (mid - t1) / (t2 - t1)
            if abs(n) <= lim:
                ivs.append((lo, hi))
                per[b[6]] += hi - lo
        ivs.sort()
        cov, end = 0.0, -1e9
        for lo, hi in ivs:
            lo = max(lo, end)
            if hi > lo:
                cov += hi - lo
                end = hi
        cover[i], nets[i] = cov, {n for n, v in per.items() if v >= 1.0}
    return cover, nets


def metrics(board: dict, c: float) -> dict:
    wires = [w for w in board["wires"] if w[6]]
    vias = [v for v in board["vias"] if v[4]]
    pads = defaultdict(list)
    for p in board["pad_list"]:
        if p.net:
            pads[p.net].append((p.cx, p.cy))
    tnets = {w[6] for w in wires}
    L = sum(_len(w) for w in wires)
    mst = sum(_mst_manhattan(pads[n]) for n in tnets)
    vnets = {v[4] for v in vias}
    out = {"tracks": len(wires), "track_mm": round(L, 2), "nets": len(tnets)}
    out["m1_vias"] = len(vias)
    out["m1_vias_per_net"] = round(len(vias) / len(tnets), 3) if tnets else 0.0
    out["m2_detour"] = round(L / mst, 3) if mst > 0 else None
    ends = defaultdict(list)
    for w in wires:
        if _len(w) > 1e-6:
            for p in ((w[0], w[1]), (w[2], w[3])):
                ends[(w[5], w[6], round(p[0], 3), round(p[1], 3))].append(w)
    bends = sum(1 for v in ends.values() if len(v) == 2 and _dang(_ang(v[0]), _ang(v[1])) >= BEND)
    out["m3_bends_per_10mm"] = round(bends * 10 / L, 3) if L > 0 else 0.0
    main = tot = 0.0
    for lay in {w[5] for w in wires}:
        ws = [w for w in wires if w[5] == lay]
        h = sum(_len(w) for w in ws if _dang(_ang(w), 0) <= ANG)
        v = sum(_len(w) for w in ws if _dang(_ang(w), 90) <= ANG)
        main += max(h, v)
        tot += sum(_len(w) for w in ws)
    out["m4_axis"] = round(main / tot, 3) if tot else None
    cover, nets = _beside(wires, c)
    out["m5_side_by_side"] = round(sum(cover.values()) / L, 3) if L else None
    best = {}
    for i, w in enumerate(wires):
        if w[6] not in best or _len(w) > _len(wires[best[w[6]]]):
            best[w[6]] = i
    out["m6_bundles"] = round(sum(1 for i in best.values() if len(nets.get(i, ())) >= 2) / len(tnets), 3) if tnets else None
    out["m7_one_layer"] = round(len(tnets - vnets) / len(tnets), 3) if tnets else None
    return out
