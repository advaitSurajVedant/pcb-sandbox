"""The seven tidiness numbers of a routed board (pcb-932l step 1), the Referee's own code: the same definitions as the
builder's informational m1-m7 (router/tidy/metrics.py, task pcb-7rus), written again here without importing router/.
It lives under scoreboard/tools/ until the scorer release that carries it (staged e12 moves it into eval/): the live
e11 guard refuses any extra file under eval/.

Units mm. A board is read with eval.structure.read_board (the scorer's own reader: wires (x1, y1, x2, y2, width, layer,
net), arcs as two chords; vias (x, y, d, span, net); pads with net, cx, cy). Wires and vias without a net are left out.
  m1_vias            netted vias; m1_vias_per_net = vias / routed nets (nets with at least one wire)
  m2_detour          wire length / sum over routed nets of the Manhattan minimum spanning tree of the net's pad centres
                     (None when that sum is 0)
  m3_bends_per_10mm  wire ends (layer, net, point rounded to 1 um) shared by exactly 2 wires turning by >= 30 deg,
                     per 10 mm of wire
  m4_axis            sum over layers of max(length within 5 deg of horizontal, of vertical) / wire length
  m5_side_by_side    share of wire length that has a wire of another net beside it: same layer, directions within 5 deg,
                     overlapping along it, centre distance at the overlap's middle <= 3 x (mean width + c)
  m6_bundles         share of routed nets whose longest wire has >= 2 other nets beside it, each over >= 1 mm
  m7_one_layer       share of routed nets with no via
Lower is better for m1-m3, higher for m4-m7 (the builder's direction; used only to count "worse" in the pick rule).
One difference from the builder's code, on purpose: the neighbour search reaches every wire within the side-by-side
distance (the builder's 2 mm grid margin can miss a neighbour of a wide wire whose limit is above 2 mm).
"""
from __future__ import annotations

import math
from collections import defaultdict

ANG = 5.0
BEND = 30.0
BAND = 3.0
OVERLAP_MM = 1.0
CELL = 2.0
EPS = 1e-6
KEYS = ("m1_vias_per_net", "m2_detour", "m3_bends_per_10mm", "m4_axis", "m5_side_by_side", "m6_bundles",
        "m7_one_layer")
HIGHER_BETTER = frozenset({"m4_axis", "m5_side_by_side", "m6_bundles", "m7_one_layer"})


def seg_len(w) -> float:
    return math.hypot(w[2] - w[0], w[3] - w[1])


def direction(w) -> float:
    return math.degrees(math.atan2(w[3] - w[1], w[2] - w[0])) % 180.0


def turn(a: float, b: float) -> float:
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def mst_manhattan(pts: list[tuple[float, float]]) -> float:
    """Prim's tree length over Manhattan distance."""
    if len(pts) < 2:
        return 0.0
    rest = {i: abs(pts[i][0] - pts[0][0]) + abs(pts[i][1] - pts[0][1]) for i in range(1, len(pts))}
    total = 0.0
    while rest:
        j = min(rest, key=lambda k: rest[k])
        total += rest.pop(j)
        for i in rest:
            d = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
            if d < rest[i]:
                rest[i] = d
    return total


def beside(wires: list[tuple], c: float) -> tuple[dict[int, float], dict[int, set]]:
    """{wire index: length of it with another net's wire beside it}, {wire index: other nets beside it over >= 1 mm}."""
    long = [i for i, w in enumerate(wires) if seg_len(w) > EPS]
    if not long:
        return {}, {}
    reach = BAND * (max(wires[i][4] for i in long) + c)  # the largest side-by-side limit on this board
    pad = math.ceil(reach / CELL)
    grid: dict[tuple, list[int]] = defaultdict(list)

    def cells(w, m: int):
        x0, x1 = sorted((w[0], w[2]))
        y0, y1 = sorted((w[1], w[3]))
        for gx in range(math.floor(x0 / CELL) - m, math.floor(x1 / CELL) + m + 1):
            for gy in range(math.floor(y0 / CELL) - m, math.floor(y1 / CELL) + m + 1):
                yield gx, gy

    for i in long:
        for g in cells(wires[i], 0):
            grid[(wires[i][5],) + g].append(i)
    cover, nets = {}, {}
    for i in long:
        a = wires[i]
        la = seg_len(a)
        ux, uy = (a[2] - a[0]) / la, (a[3] - a[1]) / la
        da = direction(a)
        near = set()
        for g in cells(a, pad):
            near.update(grid.get((a[5],) + g, ()))
        spans, per = [], defaultdict(float)
        for j in near:
            b = wires[j]
            if j == i or b[6] == a[6] or turn(da, direction(b)) > ANG:
                continue
            lim = BAND * ((a[4] + b[4]) / 2 + c)
            t1 = (b[0] - a[0]) * ux + (b[1] - a[1]) * uy
            n1 = -(b[0] - a[0]) * uy + (b[1] - a[1]) * ux
            t2 = (b[2] - a[0]) * ux + (b[3] - a[1]) * uy
            n2 = -(b[2] - a[0]) * uy + (b[3] - a[1]) * ux
            lo, hi = max(0.0, min(t1, t2)), min(la, max(t1, t2))
            if hi <= lo:
                continue
            mid = (lo + hi) / 2
            n = n1 if abs(t2 - t1) < 1e-9 else n1 + (n2 - n1) * (mid - t1) / (t2 - t1)
            if abs(n) <= lim:
                spans.append((lo, hi))
                per[b[6]] += hi - lo
        spans.sort()
        covered, end = 0.0, -math.inf
        for lo, hi in spans:
            lo = max(lo, end)
            if hi > lo:
                covered += hi - lo
                end = hi
        cover[i] = covered
        nets[i] = {n for n, v in per.items() if v >= OVERLAP_MM}
    return cover, nets


def numbers(board: dict, c: float) -> dict:
    """m1..m7 of a board read by eval.structure.read_board, with c = the board's clearance (mm)."""
    wires = [w for w in board["wires"] if w[6]]
    vias = [v for v in board["vias"] if v[4]]
    pads: dict[str, list] = defaultdict(list)
    for p in board["pad_list"]:
        if p.net:
            pads[p.net].append((p.cx, p.cy))
    routed = {w[6] for w in wires}
    total = sum(seg_len(w) for w in wires)
    tree = sum(mst_manhattan(pads[n]) for n in routed)
    out: dict = {"wires": len(wires), "wire_mm": round(total, 2), "nets": len(routed), "m1_vias": len(vias)}
    out["m1_vias_per_net"] = round(len(vias) / len(routed), 3) if routed else 0.0
    out["m2_detour"] = round(total / tree, 3) if tree > 0 else None
    ends: dict[tuple, list] = defaultdict(list)
    for w in wires:
        if seg_len(w) > EPS:
            for x, y in ((w[0], w[1]), (w[2], w[3])):
                ends[(w[5], w[6], round(x, 3), round(y, 3))].append(w)
    bends = sum(1 for ws in ends.values() if len(ws) == 2 and turn(direction(ws[0]), direction(ws[1])) >= BEND)
    out["m3_bends_per_10mm"] = round(bends * 10 / total, 3) if total > 0 else 0.0
    main = 0.0
    for lay in {w[5] for w in wires}:
        on = [w for w in wires if w[5] == lay]
        h = sum(seg_len(w) for w in on if turn(direction(w), 0.0) <= ANG)
        v = sum(seg_len(w) for w in on if turn(direction(w), 90.0) <= ANG)
        main += max(h, v)
    out["m4_axis"] = round(main / total, 3) if total else None
    cover, nets = beside(wires, c)
    out["m5_side_by_side"] = round(sum(cover.values()) / total, 3) if total else None
    longest: dict[str, int] = {}
    for i, w in enumerate(wires):
        if w[6] not in longest or seg_len(w) > seg_len(wires[longest[w[6]]]):
            longest[w[6]] = i
    out["m6_bundles"] = (round(sum(1 for i in longest.values() if len(nets.get(i, ())) >= 2) / len(routed), 3)
                         if routed else None)
    out["m7_one_layer"] = round(len(routed - {v[4] for v in vias}) / len(routed), 3) if routed else None
    return out
