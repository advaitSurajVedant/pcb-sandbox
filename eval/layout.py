"""The four layout numbers (e9 content, pcb-h325 step 2-ii; program.md "Plateau and pivot rules", definitions in
docs/PCB_GROUP_ROUTING_PLAN.md "The layout numbers"). Reported in every row beside the designer's; they decide only
ties at equal clean boards (program.md), never a tier.

RULES
  c         the board's minimum wire-to-wire gap under its rule set (<stem>.rules.json): the larger of the board's
            min_clearance and the smallest class clearance (between two wires KiCad keeps the larger of the two).
            Pad-local rules of the .kicad_dru (fine-pitch exceptions) are not wire gaps and do not count.
  wire      a segment, or an arc read as its two chords (start-mid, mid-end), with its net, layer and width. Pads,
            vias and zones are no wires. Two wires of one net never pair.
  pair      two wires of different nets on one copper layer whose directions differ by at most ANGLE_DEG (either
            sense). Along wire A, B's centre line is projected onto A; where the projections overlap, the gap is
            B's centre-line distance from A minus half of each width. The gap is linear along the overlap, so the
            part of it inside a gap range is cut exactly. A B whose centre line crosses A's line inside the
            overlap does not pair (that is copper over copper, a short for the scorer's DRC).
  side_by_side   the share of wire length that runs beside another net's wire with a gap of at most SIDE_X x c:
            per wire, the union of such stretches along it (both wires of a pair are measured, each along itself),
            summed over all wires and divided by the total wire length. 0.0 with no wire.
  wasted_mm2     over unordered pairs, measured along the wire read first: the stretches with
            SIDE_X x c < gap < min(width_a, width_b) + 2 c (wider than side by side, too narrow for another wire
            of the narrower one's width), each adding the integral of (gap - c) along it, in mm^2.
  via_spots      vias (any net, any layers) in groups: two vias whose centres are at most VIA_R mm apart are in
            one spot (program.md's 1.5 mm; the plan document's "or 3 via diameters" is not used). With "vias".
  area_per_join_mm2   the sum over wires of length x (width + c) divided by the required joins (the frozen list's
            joins on the suite's own nets, eval/connectivity.py); the same divisor for the designer's board and
            the version's. None when it is 0.
  designer  the numbers of the designer's routed board (eval.connectivity.raw_board) with the suite board's c and
            divisor, computed once by eval.rulesets freeze and frozen as <stem>.layout.json beside the rule set.
  version   the numbers of the routed board's legal copper (the board T2 reads), computed in eval.metrics.tiers;
            the row's detail "layout" holds {"version": ..., "designer": ...}.

    python3 -m eval.layout <board.kicad_pcb> <c_mm> <required>     # one board's numbers, one JSON line
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

from eval import geom, sexpr

ANGLE_DEG = 3.0
SIDE_X = 1.25
VIA_R = 1.5
CELL = 2.0
EPS = 1e-9
LAYOUT_SUFFIX = ".layout.json"
VERSION = 1


def c_of(rules: dict) -> float:
    """c from a rule set record (eval/rulesets.py's input.rules.json)."""
    board = float(rules["board_rules"]["min_clearance"]["value"])
    cls = [float(c["clearance"]["value"]) for c in rules.get("classes") or []
           if isinstance(c.get("clearance"), dict) and c["clearance"].get("value") is not None]
    return max(board, min(cls)) if cls else board


def _net(node, nm) -> str:
    n = sexpr.find(node, "net")
    if n is None or len(n) < 2:
        return ""
    args = [a for a in n[1:] if not isinstance(a, list)]
    if len(args) >= 2:
        return str(args[1])
    try:
        return nm.get(int(float(args[0])), str(args[0]))
    except ValueError:
        return str(args[0])


def wires_and_vias(tree):
    """[(x1, y1, x2, y2, width, layer, net)], [(x, y)] of a parsed board."""
    from eval import widths  # its net map reads both board forms (quoted and bare net names)

    nm = widths.netmap(tree)
    wires, vias = [], []
    for c in geom.copper(tree):
        h = sexpr.head(c)
        if h == "via":
            p = geom.xy(c, "at")
            if p is not None:
                vias.append(p)
            continue
        w, lay = sexpr.find(c, "width"), sexpr.find(c, "layer")
        try:
            width = float(w[1])
        except (TypeError, ValueError, IndexError):
            continue
        layer, net = str(lay[1]) if lay is not None and len(lay) > 1 else "", _net(c, nm)
        pts = [geom.xy(c, "start")] + ([geom.xy(c, "mid")] if h == "arc" else []) + [geom.xy(c, "end")]
        pts = [p for p in pts if p is not None]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            wires.append((x1, y1, x2, y2, width, layer, net))
    return wires, vias


def _overlap(a, b):
    """(lo, hi, gap_lo, gap_hi) of b beside a, measured along a; None when they do not pair."""
    ax, ay = a[2] - a[0], a[3] - a[1]
    la = math.hypot(ax, ay)
    bx, by = b[2] - b[0], b[3] - b[1]
    lb = math.hypot(bx, by)
    if la < EPS or lb < EPS:
        return None
    ux, uy = ax / la, ay / la
    if abs(ux * by - uy * bx) / lb > math.sin(math.radians(ANGLE_DEG)) + 1e-12:
        return None
    ends = sorted((((x - a[0]) * ux + (y - a[1]) * uy, (y - a[1]) * ux - (x - a[0]) * uy)
                   for x, y in ((b[0], b[1]), (b[2], b[3]))))
    (t0, d0), (t1, d1) = ends
    if t1 - t0 < EPS:
        return None
    lo, hi = max(0.0, t0), min(la, t1)
    if hi - lo < EPS:
        return None
    da, db = (d0 + (d1 - d0) * (t - t0) / (t1 - t0) for t in (lo, hi))
    if da * db < 0:
        return None
    half = (a[4] + b[4]) / 2
    return lo, hi, abs(da) - half, abs(db) - half


def _cut(ov, glo, ghi):
    """The part of an overlap whose gap is in [glo, ghi]: (s, e, gap_s, gap_e) or None."""
    lo, hi, ga, gb = ov
    if ghi <= glo:
        return None
    if abs(gb - ga) < EPS:
        return (lo, hi, ga, gb) if glo <= ga <= ghi else None
    f = lambda g: lo + (g - ga) / (gb - ga) * (hi - lo)  # noqa: E731
    s, e = sorted((f(glo), f(ghi)))
    s, e = max(s, lo), min(e, hi)
    if e - s < EPS:
        return None
    g = lambda t: ga + (gb - ga) * (t - lo) / (hi - lo)  # noqa: E731
    return s, e, g(s), g(e)


def _union(iv) -> float:
    tot, cur_s, cur_e = 0.0, None, None
    for s, e in sorted(iv):
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                tot += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    return tot + (cur_e - cur_s if cur_e is not None else 0.0)


def _pairs(wires, reach):
    grid = defaultdict(list)
    for i, w in enumerate(wires):
        x0, x1 = sorted((w[0], w[2]))
        y0, y1 = sorted((w[1], w[3]))
        r = reach + w[4] / 2
        for gx in range(math.floor((x0 - r) / CELL), math.floor((x1 + r) / CELL) + 1):
            for gy in range(math.floor((y0 - r) / CELL), math.floor((y1 + r) / CELL) + 1):
                grid[(w[5], gx, gy)].append(i)
    seen = set()
    for lst in grid.values():
        for k, i in enumerate(lst):
            for j in lst[k + 1:]:
                if (i, j) in seen or wires[i][6] == wires[j][6]:
                    continue
                seen.add((i, j))
                yield i, j


def via_spots(vias) -> int:
    parent = list(range(len(vias)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    grid = defaultdict(list)
    for i, (x, y) in enumerate(vias):
        grid[(math.floor(x / VIA_R), math.floor(y / VIA_R))].append(i)
    for i, (x, y) in enumerate(vias):
        gx, gy = math.floor(x / VIA_R), math.floor(y / VIA_R)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid.get((gx + dx, gy + dy), ()):
                    if j > i and math.hypot(vias[j][0] - x, vias[j][1] - y) <= VIA_R + 1e-9:
                        parent[find(i)] = find(j)
    return len({find(i) for i in range(len(vias))})


def numbers(tree, c: float, required: int) -> dict:
    """The four numbers of a parsed board, gap c in mm, divisor `required` (joins)."""
    wires, vias = wires_and_vias(tree)
    lens = [math.hypot(w[2] - w[0], w[3] - w[1]) for w in wires]
    total = sum(lens)
    wmax = max((w[4] for w in wires), default=0.0)
    reach = max(SIDE_X * c, wmax + 2 * c) + wmax / 2
    side = defaultdict(list)
    wasted = 0.0
    for i, j in _pairs(wires, reach):
        a, b = wires[i], wires[j]
        ov = _overlap(a, b)
        if ov is None:
            continue
        s = _cut(ov, -math.inf, SIDE_X * c)
        if s is not None:
            side[i].append(s[:2])
            ob = _overlap(b, a)
            sb = _cut(ob, -math.inf, SIDE_X * c) if ob is not None else None
            if sb is not None:
                side[j].append(sb[:2])
        wv = _cut(ov, SIDE_X * c, min(a[4], b[4]) + 2 * c)
        if wv is not None:
            wasted += (wv[1] - wv[0]) * ((wv[2] + wv[3]) / 2 - c)
    side_mm = sum(_union(iv) for iv in side.values())
    area = sum(ln * (w[4] + c) for ln, w in zip(lens, wires))
    return {"c_mm": round(c, 6), "wire_mm": round(total, 4), "side_by_side": round(side_mm / total, 6) if total else 0.0,
            "side_by_side_mm": round(side_mm, 4), "wasted_mm2": round(wasted, 6), "vias": len(vias),
            "via_spots": via_spots(vias), "required": required,
            "area_per_join_mm2": round(area / required, 6) if required else None}


def write_designer(bid: str, out_dir) -> dict:
    """Freeze <out_dir>/<bid>/input.layout.json: the designer's numbers with the suite board's c and divisor."""
    from eval import connectivity

    d = Path(out_dir) / bid
    c = c_of(json.loads((d / "input.rules.json").read_text()))
    req = json.loads((d / ("input" + connectivity.REQUIRED_SUFFIX)).read_text())["counts"]["required_suite_nets"]
    raw = connectivity.raw_board(bid)
    nums = numbers(sexpr.parse_file(raw), c, req)
    rec = {"version": VERSION, "board": bid, "source": str(raw.relative_to(connectivity.ROOT)),
           "source_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(), "c_mm": c, "required": req,
           "designer": nums}
    (d / ("input" + LAYOUT_SUFFIX)).write_text(json.dumps(rec, indent=1) + "\n")
    return {"id": bid, **nums}


def layout_of(input_board) -> dict | None:
    """The frozen designer numbers beside an input (<stem>.layout.json), None if there are none."""
    p = Path(input_board).with_suffix(LAYOUT_SUFFIX)
    if not p.is_file():
        return None
    d = json.loads(p.read_text())
    if not (isinstance(d, dict) and isinstance(d.get("designer"), dict) and "c_mm" in d and "required" in d):
        raise ValueError(f"{p.name}: not a layout record (c_mm, required, designer)")
    return d


if __name__ == "__main__":
    print(json.dumps(numbers(sexpr.parse_file(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]))))
