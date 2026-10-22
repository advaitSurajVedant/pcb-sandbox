"""The structure score of a board (evaluator e11; task pcb-nc4l; program.md "Plateau and pivot rules" and "Approved by
you (2026-10-21)"; docs/PCB_STRUCTURE_FIRST_PLAN.md; eval/PROTOCOL.md section 15). SHOWN IN EVERY ROW, COUNTS FOR
NOTHING: no tier, clean_pass, flag or comparison rule reads detail.structure. The check on stored runs said no twice
(scoreboard/reports/structure-check-e9.md and structure-check-e10.md); the owner's open question after the second no
(comms/rfc/2026-10-21-structure-score-second-no.md) stands at its default (a): shown, deciding nothing. Moved from
scoreboard/tools/structure_score.py (VERSION 3, sha256 3dcdbfac), numbers unchanged; the step-2 command line is
dropped, the keyed record and the freeze command are new.

RULES (fixed before the first number was read)
  board area    KiCad's own board polygon (pcbnew GetBoardPolygonOutlines, the call P0 makes in eval/placement.py), read
                from the suite's input board and used for the designer's board and every version's board of that board
                (T0 and P0 keep the outline fixed). Its holes (cutouts) are not board area. When KiCad says the outline
                does not close, KiCad's own fallback polygon is used and the record says outline "fallback".
  c, w          c = eval.layout.c_of(the board's rule set), w = the rule set's min_track_width (mm).
  designer      the designer's routed board (eval.connectivity.raw_board) as KiCad 9.0.8 resaves it (pcbnew LoadBoard +
                SaveBoard, once, into a cache folder): the raw files are older KiCad formats whose parts ("module")
                the pad reader does not see, and the resave moves no copper. A board read with parts but no pads is
                refused, never scored as padless.
  copper        per copper layer of the board's stack: pads with copper on that layer, vias on the layers they span
                (a via listing F.Cu and B.Cu spans all), wires on that layer (segments; an arc as its two chords,
                eval.layout.wires_and_vias). Zones and zone fills are not copper here: a pour is no wire, and the
                designer's board and the version's lose them alike.
  open_spaces   per layer: free = (board area shrunk by c) minus (copper grown by c); usable = free shrunk by w/2 and
                grown back by w/2 (what can still hold a wire of width w at gap c). open_spaces = the number of separate
                parts of usable (area over AREA_EPS), summed over the layers, then per connection drawn. Fewer is
                better. Two wires side by side across a board leave 2; the same two with a gap of w + 2c or more
                between them leave 3.
  side_by_side, wasted_mm2, via_spots   eval.layout's e9 numbers (SIDE_X 1.25, VIA_R 1.5 mm, wasted = the stretches
                with 1.25 c < gap < width + 2 c), as each scored row stores them in detail.layout (version, designer);
                wasted_mm2 and via_spots then per connection drawn.
  drawn         connections drawn: per net (name not empty) of the board, its pads minus the separate pieces those pads
                form through that net's own copper (pads, wires and vias that touch on a shared copper layer; the copper
                above, so no zones), summed. Each board's own count, the version's and the designer's alike.
  per connection   open_spaces, wasted_mm2 and via_spots are count / drawn, on the version's board and the designer's
                alike; None when drawn is 0 (undefined, left out of S like a number whose designer value is 0). The raw
                counts are kept in detail.raw. (VERSION 2 compared raw counts; the e9 stored-runs check said no, and
                at the stage raw counts favour a sparse unfinished first pass, so the owner chose answer (a) of
                comms/rfc/2026-10-21-structure-score-weights.md, 2026-10-21.)
  groups        from the input board's pads only, so they are the same for the designer and every version, and no
                version or model chooses its own: a member is a net with exactly two copper pads, on two different
                footprints (footprint = reference + uuid); two members are linked when they join the same two footprints
                and their pads are at most LINK_MM apart (centre to centre) on each of the two; a group is a connected
                set of linked members, 2 or more ("pins that start close together and end close together").
  bundle_breaks per group, on the board's wires: crossings + splits.
                crossing: a point where a wire of one member crosses or touches a wire of another member in plan view
                (any two layers; on one layer it is a short as well), counted once per member pair and point on a
                POINT_GRID mm grid. Swapping lanes needs a crossing, so swaps are counted here.
                split: a member with wire whose share of wire length beside a wire of another member of its group
                (same layer, eval.layout's pairing: directions within 3 deg, gap under w + 2c, i.e. no wire of width
                w fits between them at gap c, the open-space test) is below SPLIT_SHARE. A member with no wire is no
                split (its open joins are T2's), and neither is a member none of whose group mates has wire (there
                is nothing to stay beside). (VERSION 1 used gap at most SIDE_X x c here; the lead's ruling of
                REVIEW c20261021-151440-c1 replaced it before any check number was read: designers keep grouped
                wires wider apart than 1.25 c, so 419 of 481 designer group nets were splits.)
  ratio         version / designer per number; None when the designer's number is 0 (both raw numbers are kept). Better
                is lower for open_spaces, wasted_mm2, via_spots and bundle_breaks, higher for side_by_side.
  score S       the check's score (runs/referee/pcb-nc4l/check_stage.py, fixed before its numbers were read): per number
                with a designer value > 0, q = version / designer (designer / version for side_by_side; version 0 there
                = q CLIP), clipped to [1/CLIP, CLIP]; S = the mean of log2(q) over those numbers, equal weights; None
                when no number has a designer value > 0. Lower = better structure, 0 = like the designer. Shown in every
                row, decides nothing: the check (runs/referee/pcb-nc4l/check_stage.py, rules unchanged) said no on the
                e9 stored runs and again on v34's and js-v5's e10 stored runs (D -0.0345, p 0.589).
  record        frozen once per suite board by `python -m eval.structure freeze <rs suite>` (e11) into
                eval/structure_records/<suite>.json: c, w, KiCad's board polygon points of the suite's input board,
                the groups, and the designer's open_spaces (per connection), bundle_breaks and drawn (detail kept).
                Its key is the sha256 of the board's <stem>.layout.json, e9's frozen layout file, which eval.run_suite
                and eval.e2e put beside every board tiers() scores (the placed board's too). So the rs2 suites stay as
                they are: no new suite and no new file beside a board. The 91 rs2 boards hold 91 different keys; a key
                held by two different records (beyond "board") is refused at freeze and reads as an error block at
                scoring. The designer's other three numbers come from .layout.json, read from the row's detail.layout
                (wasted_mm2 and via_spots divided by the record's drawn). At scoring no KiCad call is made: the area is
                rebuilt from the frozen points.
  row block     row_block(the board tiers() scores, its legal tree, detail.layout) -> detail.structure, or no key when
                the board has no layout file or no record (smoke boards, hidden-test boards): the version's five
                numbers on the legal copper (the board T2 and detail.layout read), the designer's, ratio, S, both
                drawn, "counts": False. Any failure inside it is written as {"error": ...} in the block and never
                changes the row (no flag, no tier): the score counts for nothing.

    uv run python -m eval.structure freeze <rs suite> --cache <dir> [--cpus 0-7,16-23]
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from eval import geom, layout, rulesets, sexpr  # noqa: E402

LINK_MM = 2.6
SPLIT_SHARE = 0.5
POINT_GRID = 0.01
AREA_EPS = 1e-6
QUAD = 4
VERSION = 3
NUMBERS = ("open_spaces", "side_by_side", "wasted_mm2", "via_spots", "bundle_breaks")
PER_CONNECTION = ("open_spaces", "wasted_mm2", "via_spots")
LOWER_BETTER = {"open_spaces": True, "side_by_side": False, "wasted_mm2": True, "via_spots": True, "bundle_breaks": True}
KICAD_PYTHON = "/usr/bin/python3"
KICAD_VERSION = "9.0.8"

_OUTLINE = r'''
import json, sys
import pcbnew
if pcbnew.Version().split("+")[0] != sys.argv[1]:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)
def pts(ch):
    return [[ch.CPoint(j).x / 1e6, ch.CPoint(j).y / 1e6] for j in range(ch.PointCount())]
for path in sys.argv[2:]:
    b = pcbnew.LoadBoard(path)
    ps = pcbnew.SHAPE_POLY_SET()
    closed = bool(b.GetBoardPolygonOutlines(ps))
    polys = [{"outer": pts(ps.Outline(i)), "holes": [pts(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]}
             for i in range(ps.OutlineCount())]
    print(json.dumps({"ok": True, "path": path, "closed": closed, "polys": polys}))
'''

_RESAVE = r'''
import json, sys
import pcbnew
if pcbnew.Version().split("+")[0] != sys.argv[1]:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)
args = sys.argv[2:]
for src, dst in zip(args[0::2], args[1::2]):
    b = pcbnew.LoadBoard(src)
    print(json.dumps({"ok": bool(pcbnew.SaveBoard(dst, b)), "src": src, "dst": dst}))
'''


# ------------------------------------------------------------------ reading a board


def outlines(paths, timeout: float = 600.0) -> dict:
    """{path: {"closed": bool, "area": shapely geometry}} from KiCad's board polygon, one KiCad process for all."""
    if not paths:
        return {}
    p = subprocess.run([KICAD_PYTHON, "-c", _OUTLINE, KICAD_VERSION, *map(str, paths)],
                       capture_output=True, text=True, timeout=timeout)
    out = {}
    for ln in p.stdout.splitlines():
        if not ln.startswith("{"):
            continue
        r = json.loads(ln)
        if not r.get("ok"):
            raise RuntimeError(f"outline: {r.get('error')}")
        out[r["path"]] = {"closed": r["closed"], "area": area_of(r["polys"]), "polys": r["polys"]}
    missing = [str(x) for x in paths if str(x) not in out]
    if missing:
        raise RuntimeError(f"outline: no answer for {missing[:3]} (exit {p.returncode}: {p.stderr[-300:]})")
    return out


def area_of(polys) -> object:
    """Shapely board area from KiCad polygon points [{"outer": [[x, y]...], "holes": [[[x, y]...]...]}]."""
    ps = [Polygon(q["outer"], q["holes"]).buffer(0) for q in polys if len(q["outer"]) >= 3]
    return unary_union(ps) if ps else Polygon()


def resave_all(pairs, timeout: float = 1200.0) -> None:
    """KiCad 9.0.8 load + save of each (src, dst) pair whose dst does not exist yet, one KiCad process for all."""
    todo = [(s, d) for s, d in pairs if not Path(d).is_file()]
    if not todo:
        return
    for _, d in todo:
        Path(d).parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run([KICAD_PYTHON, "-c", _RESAVE, KICAD_VERSION, *[str(x) for sd in todo for x in sd]],
                       capture_output=True, text=True, timeout=timeout)
    done = {json.loads(ln)["dst"] for ln in p.stdout.splitlines() if ln.startswith("{") and json.loads(ln).get("ok")}
    bad = [str(d) for _, d in todo if str(d) not in done or not Path(d).is_file()]
    if bad:
        raise RuntimeError(f"resave failed for {bad[:3]} (exit {p.returncode}: {p.stderr[-300:]})")


def stack(tree) -> list[str]:
    n = rulesets.copper_layers(tree)
    return ["F.Cu"] + [f"In{i}.Cu" for i in range(1, max(0, n - 2) + 1)] + (["B.Cu"] if n >= 2 else [])


def vias_of(tree, layers) -> list[tuple]:
    """[(x, y, diameter, frozenset(layers), net)]."""
    nm, out = geom.netmap(tree), []
    for c in geom.copper(tree):
        if sexpr.head(c) != "via":
            continue
        p, s = geom.xy(c, "at"), sexpr.find(c, "size")
        if p is None or s is None:
            continue
        lay = [str(a) for a in (sexpr.find(c, "layers") or [None])[1:] if not isinstance(a, list)]
        idx = sorted(layers.index(a) for a in lay if a in layers)
        span = frozenset(layers if len(idx) < 2 else layers[idx[0]:idx[-1] + 1])
        out.append((p[0], p[1], float(s[1]), span, geom.net_of(c, nm)))
    return out


def read_board(path) -> dict:
    tree = sexpr.parse_file(path)
    try:
        return read_tree(tree)
    except ValueError as e:
        raise ValueError(f"{Path(path).name}: {e}") from None


def read_tree(tree) -> dict:
    layers = stack(tree)
    wires = layout.wires_and_vias(tree)[0]
    pads = rulesets.read_pads(tree)[0]
    parts = sexpr.children(tree, "footprint") + sexpr.children(tree, "module")
    if parts and not pads:
        raise ValueError(f"{len(parts)} parts but no pad read (old format? resave it with KiCad)")
    return {"layers": layers, "wires": wires, "vias": vias_of(tree, layers),
            "pads": [(tuple(map(tuple, p.poly)), frozenset(p.cu)) for p in pads if len(p.poly) >= 3],
            "pad_list": pads}


# ------------------------------------------------------------------ open spaces


def _parts(g) -> int:
    if g.is_empty:
        return 0
    return sum(1 for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > AREA_EPS)


def open_spaces(area, layers, wires, vias, pads, c: float, w: float) -> dict:
    """{"total": n, "per_layer": {layer: n}}; wires (x1, y1, x2, y2, width, layer, net), vias (x, y, d, layers[, net]),
    pads (poly points, layers)."""
    inner = area.buffer(-c, quad_segs=QUAD)
    per = {}
    for L in layers:
        items = [LineString([(a[0], a[1]), (a[2], a[3])]).buffer(a[4] / 2 + c, quad_segs=QUAD)
                 if (a[0], a[1]) != (a[2], a[3]) else Point(a[0], a[1]).buffer(a[4] / 2 + c, quad_segs=QUAD)
                 for a in wires if a[5] == L]
        items += [Point(x, y).buffer(d / 2 + c, quad_segs=QUAD) for x, y, d, span, *_ in vias if L in span]
        items += [Polygon(poly).buffer(c, quad_segs=QUAD) for poly, cu in pads if L in cu]
        free = inner.difference(unary_union(items)) if items else inner
        usable = free.buffer(-w / 2, quad_segs=QUAD).buffer(w / 2, quad_segs=QUAD) if not free.is_empty else free
        per[L] = _parts(usable)
    return {"total": sum(per.values()), "per_layer": per}


# ------------------------------------------------------------------ connections drawn


def connections_drawn(board: dict) -> int:
    """Per net: its pads minus the separate pieces they form through the net's own pads, wires and vias (touching on a
    shared copper layer), summed over the nets with a name. A read board (read_board)."""
    from shapely import STRtree

    items = []  # (shape, layers, net, is pad)
    for p in board["pad_list"]:
        if p.net:
            g = Polygon(p.poly) if len(p.poly) >= 3 else Point(p.cx, p.cy)
            items.append((g, frozenset(p.cu), p.net, True))
    for x1, y1, x2, y2, wd, lay, net in board["wires"]:
        if net:
            g = LineString([(x1, y1), (x2, y2)]) if (x1, y1) != (x2, y2) else Point(x1, y1)
            items.append((g.buffer(wd / 2, quad_segs=QUAD), frozenset([lay]), net, False))
    for x, y, d, span, net in board["vias"]:
        if net:
            items.append((Point(x, y).buffer(d / 2, quad_segs=QUAD), span, net, False))
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    if items:
        shapes = [it[0] for it in items]
        a, b = STRtree(shapes).query(shapes, predicate="intersects")
        for i, j in zip(a.tolist(), b.tolist()):
            if i < j and items[i][2] == items[j][2] and items[i][1] & items[j][1]:
                parent[find(i)] = find(j)
    pads, pieces = defaultdict(int), defaultdict(set)
    for i, (_, _, net, is_pad) in enumerate(items):
        if is_pad:
            pads[net] += 1
            pieces[net].add(find(i))
    return sum(pads[n] - len(pieces[n]) for n in pads)


def per_connection(raw: dict, drawn: int) -> dict:
    """raw with its open_spaces, wasted_mm2 and via_spots (those present) divided by drawn; None when drawn is 0."""
    return raw | {k: (round(raw[k] / drawn, 6) if drawn and isinstance(raw[k], (int, float)) else None)
                  for k in PER_CONNECTION if k in raw}


# ------------------------------------------------------------------ groups and bundle breaks


def groups_of(pads, link_mm: float = LINK_MM) -> list[list[str]]:
    """Groups of member nets (sorted), from pad records with ref, fp_uuid, net, cx, cy."""
    by_net = defaultdict(list)
    for p in pads:
        if p.net:
            by_net[p.net].append(p)
    pairs = defaultdict(list)  # (fp a, fp b) -> [(net, (xa, ya), (xb, yb))]
    for net, ps in by_net.items():
        if len(ps) != 2:
            continue
        ka, kb = ((p.ref, p.fp_uuid) for p in ps)
        if ka == kb:
            continue
        a, b = sorted(ps, key=lambda p: (p.ref, str(p.fp_uuid)))
        pairs[((a.ref, a.fp_uuid), (b.ref, b.fp_uuid))].append((net, (a.cx, a.cy), (b.cx, b.cy)))
    out = []
    for mem in pairs.values():
        parent = list(range(len(mem)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for i in range(len(mem)):
            for j in range(i + 1, len(mem)):
                if math.dist(mem[i][1], mem[j][1]) <= link_mm + 1e-9 and math.dist(mem[i][2], mem[j][2]) <= link_mm + 1e-9:
                    parent[find(i)] = find(j)
        comp = defaultdict(list)
        for i, m in enumerate(mem):
            comp[find(i)].append(m[0])
        out += [sorted(v) for v in comp.values() if len(v) >= 2]
    return sorted(out)


def _cross_points(a, b):
    """Plan-view points where segments a and b meet (the middle of a shared stretch for collinear ones)."""
    (x1, y1, x2, y2), (x3, y3, x4, y4) = a[:4], b[:4]
    if max(x1, x2) < min(x3, x4) or max(x3, x4) < min(x1, x2) or max(y1, y2) < min(y3, y4) or max(y3, y4) < min(y1, y2):
        return []
    dx1, dy1, dx2, dy2 = x2 - x1, y2 - y1, x4 - x3, y4 - y3
    den = dx1 * dy2 - dy1 * dx2
    tol = 1e-12
    if abs(den) > tol:
        t = ((x3 - x1) * dy2 - (y3 - y1) * dx2) / den
        u = ((x3 - x1) * dy1 - (y3 - y1) * dx1) / den
        if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
            return [(x1 + t * dx1, y1 + t * dy1)]
        return []
    if abs((x3 - x1) * dy1 - (y3 - y1) * dx1) > 1e-9 * max(1.0, math.hypot(dx1, dy1)):
        return []  # parallel, apart
    la = dx1 * dx1 + dy1 * dy1
    if la < tol:
        return []
    t3 = ((x3 - x1) * dx1 + (y3 - y1) * dy1) / la
    t4 = ((x4 - x1) * dx1 + (y4 - y1) * dy1) / la
    lo, hi = max(0.0, min(t3, t4)), min(1.0, max(t3, t4))
    if hi < lo - 1e-9:
        return []
    t = (lo + hi) / 2
    return [(x1 + t * dx1, y1 + t * dy1)]


def bundle_breaks(groups, wires, c: float, w: float, beside_gap: float | None = None) -> dict:
    """{"total", "crossings", "splits", "groups", "members", "members_with_wire"} over the groups.
    beside_gap: the largest gap that counts as beside (default the rule, w + 2c; VERSION 1's SIDE_X x c only for the
    note that compares the two)."""
    gmax = w + 2 * c if beside_gap is None else beside_gap
    by_net = defaultdict(list)
    for wr in wires:
        if (wr[0], wr[1]) != (wr[2], wr[3]):
            by_net[wr[6]].append(wr)
    crossings = splits = with_wire = 0
    for g in groups:
        for i, ni in enumerate(g):
            for nj in g[i + 1:]:
                pts = set()
                for a in by_net[ni]:
                    for b in by_net[nj]:
                        pts |= {(round(x / POINT_GRID), round(y / POINT_GRID)) for x, y in _cross_points(a, b)}
                crossings += len(pts)
        for n in g:
            segs = by_net[n]
            if not segs:
                continue
            with_wire += 1
            mates = [w for m in g if m != n for w in by_net[m]]
            if not mates:
                continue
            total = beside = 0.0
            for a in segs:
                ln = math.hypot(a[2] - a[0], a[3] - a[1])
                total += ln
                iv = []
                for b in mates:
                    if b[5] != a[5]:
                        continue
                    ov = layout._overlap(a, b)
                    s = layout._cut(ov, -math.inf, gmax) if ov is not None else None
                    if s is not None:
                        iv.append(s[:2])
                beside += layout._union(iv)
            if total > 0 and beside / total < SPLIT_SHARE:
                splits += 1
    return {"total": crossings + splits, "crossings": crossings, "splits": splits, "groups": len(groups),
            "members": sum(len(g) for g in groups), "members_with_wire": with_wire}


# ------------------------------------------------------------------ one board


def ratios(version: dict, designer: dict) -> dict:
    out = {}
    for k in NUMBERS:
        v, d = version.get(k), designer.get(k)
        out[k] = round(v / d, 6) if isinstance(v, (int, float)) and isinstance(d, (int, float)) and d else None
    return out


def structure(board: dict, area, groups, c: float, w: float, stored_layout: dict | None) -> dict:
    """The five numbers of one read board (read_board), open_spaces, wasted_mm2 and via_spots per connection drawn, and
    drawn; stored_layout = a row's detail.layout side (raw counts, or None)."""
    os_ = open_spaces(area, board["layers"], board["wires"], board["vias"], board["pads"], c, w)
    bb = bundle_breaks(groups, board["wires"], c, w)
    raw = {"open_spaces": os_["total"], "bundle_breaks": bb["total"]}
    if stored_layout is not None:
        raw |= {k: stored_layout[k] for k in ("side_by_side", "wasted_mm2", "via_spots")}
    n = connections_drawn(board)
    rec = per_connection(raw, n) | {"drawn": n}
    rec["detail"] = {"raw": {k: raw[k] for k in PER_CONNECTION if k in raw},
                     "open_spaces_per_layer": os_["per_layer"], "bundle": bb}
    return rec


# ------------------------------------------------------------------ the score, the frozen record, the row block

CLIP = 8.0
SUFFIX = ".structure.json"
LAYOUT_KEYS = ("side_by_side", "wasted_mm2", "via_spots")


def logq(k: str, v, d) -> float | None:
    """log2 of the clipped quality ratio of number k (version v, designer d); None when d is not a number > 0."""
    if not isinstance(d, (int, float)) or isinstance(d, bool) or not d > 0 or not isinstance(v, (int, float)):
        return None
    q = (CLIP if not v else d / v) if not LOWER_BETTER[k] else v / d
    return math.log2(min(CLIP, max(1 / CLIP, q)))


def score(version: dict, designer: dict) -> dict:
    """{"S": mean log2 q over the numbers with a designer value > 0 (None if none), "per": {k: log2 q or None}}."""
    per = {k: logq(k, version.get(k), designer.get(k)) for k in NUMBERS}
    used = [x for x in per.values() if x is not None]
    return {"S": round(sum(used) / len(used), 6) if used else None,
            "per": {k: (round(x, 6) if x is not None else None) for k, x in per.items()}, "n_used": len(used)}


def freeze_record(bid: str, input_board, rules: dict, designer_board, outline: dict) -> dict:
    """The frozen record of one rule-set board: outline = outlines()[input] (closed, polys); designer_board = the
    KiCad 9.0.8 resave of the designer's routed board."""
    import hashlib

    c, w = layout.c_of(rules), float(rules["board_rules"]["min_track_width"]["value"])
    inp = read_board(input_board)
    groups = groups_of(inp["pad_list"])
    des = structure(read_board(designer_board), area_of(outline["polys"]), groups, c, w, None)
    return {"version": VERSION, "board": bid, "c_mm": c, "w_mm": w,
            "outline": "closed" if outline["closed"] else "fallback", "polys": outline["polys"], "groups": groups,
            "designer": {k: des[k] for k in ("open_spaces", "bundle_breaks", "drawn")},
            "designer_detail": des["detail"],
            "designer_source_sha256": hashlib.sha256(Path(designer_board).read_bytes()).hexdigest(),
            "rules": {"LINK_MM": LINK_MM, "SPLIT_SHARE": SPLIT_SHARE, "POINT_GRID": POINT_GRID, "AREA_EPS": AREA_EPS,
                      "QUAD": QUAD, "CLIP": CLIP, "KICAD": KICAD_VERSION}}


RECORDS = ROOT / "eval" / "structure_records"
REC_KEYS = {"c_mm", "w_mm", "polys", "groups", "designer"}
_INDEX: dict | None = None


def _sha256(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def index(records_dir=None) -> dict:
    """{sha256 of a board's input.layout.json: record} over every <records_dir>/*.json (eval/structure_records/ by
    default, read once); a key held by two records that differ beyond "board" maps to None (refused)."""
    global _INDEX
    if records_dir is None and _INDEX is not None:
        return _INDEX
    out: dict = {}
    for f in sorted(Path(records_dir or RECORDS).glob("*.json")):
        for _bid, e in sorted(json.loads(f.read_text())["boards"].items()):
            k, rec = e["layout_sha256"], e["record"]
            if k not in out:
                out[k] = rec
            elif out[k] is not None and {**out[k], "board": None} != {**rec, "board": None}:
                out[k] = None
    if records_dir is None:
        _INDEX = out
    return out


def record_of(input_board, records_dir=None) -> dict | None:
    """The frozen record of the board tiers() scores, found by the sha256 of its <stem>.layout.json; None when the
    board has no layout file or its key has no record. Raises ValueError on a refused key or a malformed record."""
    p = Path(input_board).with_suffix(layout.LAYOUT_SUFFIX)
    if not p.is_file():
        return None
    k = _sha256(p)
    idx = index(records_dir)
    if k not in idx:
        return None
    rec = idx[k]
    if rec is None:
        raise ValueError(f"{p.name}: two different structure records hold its key {k[:12]}")
    if not (isinstance(rec, dict) and REC_KEYS <= set(rec)):
        raise ValueError(f"{p.name}: not a structure record (c_mm, w_mm, polys, groups, designer)")
    return rec


def row_block(input_board, legal_tree, lay: dict | None, records_dir=None) -> dict | None:
    """detail.structure of a tiers() row (e11): None when the board has no record; never raises."""
    try:
        rec = record_of(input_board, records_dir)
    except Exception as e:  # noqa: BLE001 - recorded in the block, never raised into tiers()
        return {"tool_version": VERSION, "counts": False, "error": f"{type(e).__name__}: {e}"[:300]}
    return None if rec is None else block(legal_tree, rec, lay)


def block(legal_tree, rec: dict, lay: dict | None) -> dict:
    """detail.structure of a row: never raises (the score counts for nothing, so it can't change a row)."""
    try:
        if not lay or not isinstance(lay.get("version"), dict) or not isinstance(lay.get("designer"), dict):
            raise ValueError("no detail.layout on the row (the three e9 numbers come from it)")
        nd = rec["designer"].get("drawn")
        if not isinstance(nd, int) or isinstance(nd, bool):
            raise ValueError("the record has no designer drawn (frozen before VERSION 3: freeze it again)")
        c, w = float(rec["c_mm"]), float(rec["w_mm"])
        ver = structure(read_tree(legal_tree), area_of(rec["polys"]), rec["groups"], c, w, lay["version"])
        v = {k: ver[k] for k in NUMBERS}
        d = dict(rec["designer"]) | per_connection({k: lay["designer"][k] for k in LAYOUT_KEYS}, nd)
        d = {k: d[k] for k in NUMBERS}
        sc = score(v, d)
        return {"tool_version": VERSION, "counts": False, "version": v, "designer": d, "ratio": ratios(v, d),
                "S": sc["S"], "logq": sc["per"], "n_used": sc["n_used"], "drawn": {"version": ver["drawn"],
                "designer": nd}, "outline": rec.get("outline"), "detail": ver["detail"]}
    except Exception as e:  # noqa: BLE001 - recorded in the block, never raised into tiers()
        return {"tool_version": VERSION, "counts": False, "error": f"{type(e).__name__}: {e}"[:300]}


def _cpus(spec: str) -> set[int]:
    out = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out |= set(range(int(a), int(b or a) + 1))
    return out


def freeze(suite: str, cache_dir, out_dir=None, dest=None) -> dict:
    """Write <out_dir>/<suite>.json (eval/structure_records/ by default) once, from the rs suite's own boards built
    under runs/ (eval.rs_cases: every file sha256-checked) and KiCad 9.0.8's resaves of the designers' boards."""
    from eval import connectivity, rs_cases
    from eval.suites import build

    out = Path(out_dir or RECORDS) / f"{suite}.json"
    if out.exists():
        raise FileExistsError(f"{out} exists: records are frozen once")
    man_p = Path(rs_cases.resolve(suite))
    where = Path(dest or ROOT / "runs" / "structure-freeze" / suite)
    if suite.startswith("place-"):
        from eval import place_suite

        _man, root = rs_cases.place_view(man_p, place_suite.BOARDS, where)
        inputs = {b["id"]: root / b["id"] / "input.kicad_pcb" for b in _man["boards"]}
    else:
        inputs = {c["id"]: Path(c["input"]) for c in rs_cases.cases(man_p, where)}
    ol = outlines(list(inputs.values()))
    cache = Path(cache_dir)
    resave_all([(connectivity.raw_board(b), cache / f"{b}.kicad_pcb") for b in inputs])
    boards = {}
    for b, ip in sorted(inputs.items()):
        rules = json.loads(ip.with_suffix(".rules.json").read_text())
        rec = freeze_record(b, ip, rules, cache / f"{b}.kicad_pcb", ol[str(ip)])
        boards[b] = {"layout_sha256": _sha256(ip.with_suffix(layout.LAYOUT_SUFFIX)), "record": rec}
    keys = [e["layout_sha256"] for e in boards.values()]
    if len(set(keys)) != len(keys):
        raise ValueError(f"{suite}: two boards share a layout key")
    doc = {"suite": suite, "manifest": str(man_p.relative_to(ROOT)), "manifest_sha256": build.sha256(man_p),
           "tool_version": VERSION, "kicad": KICAD_VERSION, "key": "sha256 of the board's input.layout.json",
           "boards": boards}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, sort_keys=True) + "\n")
    return doc


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="python -m eval.structure")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("freeze", help="freeze an rs suite's records into eval/structure_records/")
    f.add_argument("suite")
    f.add_argument("--cache", required=True, help="folder for KiCad 9.0.8's resaves of the designers' boards")
    f.add_argument("--cpus", default="")
    a = ap.parse_args(argv)
    if a.cpus:
        os.sched_setaffinity(0, _cpus(a.cpus))
    t0 = time.time()
    d = freeze(a.suite, a.cache)
    print(json.dumps({"suite": a.suite, "boards": len(d["boards"]), "s": round(time.time() - t0, 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
