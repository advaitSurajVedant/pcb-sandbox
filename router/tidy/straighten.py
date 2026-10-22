"""Straightening post-pass (tidy-small-v2, task pcb-mi9j). Opt-in; acts on routed straight segments only.

For each net and copper layer the routed segments form chains (paths through points that touch nothing else: no
pad, via, third segment). A stretch of a chain is replaced by 1 or 2 segments (directions 0/45/90 deg) when that lowers
the count of turns of 30 deg or more, does not lengthen the wire by more than SLACK, and the new segments keep
clearance c from every other-net pad, via and wire on that layer. Collinear neighbours are merged. Never touches input
copper (segments whose uuid is in the input board), arcs, vias or pads. Whole-board legality is checked by the caller
(DRC); this module's own check is geometric only. Units mm.
"""
from __future__ import annotations

import math
import re
import uuid as _uuid
from collections import defaultdict
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

from eval import geom, rulesets, sexpr

SLACK = 1.02
SEG_RE = re.compile(r"\t\(segment\n(?:\t\t[^\n]*\n)+?\t\)\n")
F = r"(-?\d+(?:\.\d+)?)"
DIRS = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 45)]
BEND = 30.0


def _key(p):
    return (round(p[0], 3), round(p[1], 3))


def _turn(a, b, c):
    """Direction change (deg) at b for a->b->c."""
    a1 = math.atan2(b[1] - a[1], b[0] - a[0])
    a2 = math.atan2(c[1] - b[1], c[0] - b[0])
    d = abs(math.degrees(a1 - a2)) % 360.0
    return min(d, 360.0 - d)


def _turns(pts):
    return sum(1 for i in range(1, len(pts) - 1) if _turn(pts[i - 1], pts[i], pts[i + 1]) >= BEND)


def _plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


class Seg:
    __slots__ = ("a", "b", "w", "layer", "net", "uid", "text", "fixed")

    def __init__(self, a, b, w, layer, net, uid, text, fixed):
        self.a, self.b, self.w, self.layer, self.net, self.uid, self.text, self.fixed = a, b, w, layer, net, uid, text, fixed


def parse_segments(text: str, input_uuids: set) -> list[Seg]:
    out = []
    for m in SEG_RE.finditer(text):
        t = m.group(0)
        try:
            s = re.search(rf"\(start {F} {F}\)", t)
            e = re.search(rf"\(end {F} {F}\)", t)
            w = re.search(rf"\(width {F}\)", t)
            lay = re.search(r'\(layer "([^"]+)"\)', t)
            net = re.search(r"\(net (\d+)\)", t)
            uid = re.search(r'\(uuid "([^"]+)"\)', t)
        except Exception:
            continue
        if not (s and e and w and lay and net and uid):
            continue
        out.append(Seg((float(s[1]), float(s[2])), (float(e[1]), float(e[2])), float(w[1]), lay[1], int(net[1]),
                       uid[1], t, uid[1] in input_uuids or "(locked" in t))
    return out


def _f(x: float) -> str:
    return f"{x:.6f}".rstrip("0").rstrip(".")


def seg_text(a, b, w, layer, net) -> str:
    return (f"\t(segment\n\t\t(start {_f(a[0])} {_f(a[1])})\n\t\t(end {_f(b[0])} {_f(b[1])})\n\t\t(width {w:g})\n"
            f'\t\t(layer "{layer}")\n\t\t(net {net})\n\t\t(uuid "{_uuid.uuid4()}")\n\t)\n')


def rules_of(input_board, c: float) -> tuple[float, float]:
    """(clearance, copper-to-edge) from the input board's project file: the largest clearance of any class (a safe
    bound for every pair), the board's edge clearance. c is the floor."""
    import json
    pro = Path(input_board).with_suffix(".kicad_pro")
    cl, edge = c, 0.5
    if pro.is_file():
        try:
            j = json.loads(pro.read_text())
            r = j.get("board", {}).get("design_settings", {}).get("rules", {})
            cl = max(cl, float(r.get("min_clearance") or 0))
            edge = max(float(r.get("min_copper_edge_clearance") or 0), 0.3)
            for k in (j.get("net_settings", {}).get("classes") or []):
                if isinstance(k.get("clearance"), (int, float)):
                    cl = max(cl, float(k["clearance"]))
        except (ValueError, OSError):
            pass
    return cl + 0.02, edge + 0.02


def straighten(src, dst, input_board, c: float) -> dict:
    """Read routed board `src`, write the straightened board to `dst`. Returns counts."""
    from eval import structure
    c, edge_c = rules_of(input_board, c)
    area = structure.outlines([input_board])[str(input_board)]["area"]
    keep_in = area.buffer(-edge_c) if not area.is_empty else None
    text = Path(src).read_text()
    itree = sexpr.parse_file(input_board)
    in_uuids = {u for ch in geom.copper(itree) if (u := geom.uuid_of(ch))}
    segs = parse_segments(text, in_uuids)
    tree = sexpr.parse(text)
    nm = geom.netmap(tree)  # number -> name
    pads = rulesets.read_pads(tree)[0]
    vias = []
    for ch in geom.copper(tree):
        if sexpr.head(ch) == "via":
            p, sz, nn = geom.xy(ch, "at"), sexpr.find(ch, "size"), sexpr.find(ch, "net")
            if p and sz:
                vias.append((p, float(sz[1]) / 2, int(nn[1]) if nn else -1))
    arcs = []  # arcs are obstacles (as chords) and pin their endpoints
    for ch in geom.copper(tree):
        if sexpr.head(ch) == "arc":
            pts = [geom.xy(ch, k) for k in ("start", "mid", "end")]
            w, lay, nn = sexpr.find(ch, "width"), sexpr.find(ch, "layer"), sexpr.find(ch, "net")
            if all(pts) and w and lay:
                for p, q in zip(pts, pts[1:]):
                    arcs.append(Seg(p, q, float(w[1]), str(lay[1]), int(nn[1]) if nn else -1, "", "", True))
    layers = sorted({s.layer for s in segs})
    # static obstacles per layer: (geometry, net-number-or-name-key, extra clearance radius)
    static = {}
    for L in layers:
        g, owner = [], []
        for p in pads:
            if L in p.cu:
                g.append(Polygon(p.poly).buffer(0))
                owner.append(("n", p.net))
        for (xy, r, n) in vias:
            g.append(Point(xy).buffer(r, 8))
            owner.append(("i", n))
        static[L] = (g, owner)
    name_of = lambda n: nm.get(n) if isinstance(nm, dict) else None  # noqa: E731
    # anchors: pad/via/arc points per net number
    anchor = set()
    for p in pads:
        anchor.add(("p", round(p.cx, 2), round(p.cy, 2)))
    stats = {"chains": 0, "edits": 0, "merged": 0, "removed_turns": 0}
    by = defaultdict(list)
    for s in segs:
        by[(s.net, s.layer)].append(s)
    removed, added = set(), []

    def live_segments(L):
        return [s for s in segs if s.layer == L and s.uid not in removed] + [s for s in added if s.layer == L] + \
            [s for s in arcs if s.layer == L]

    for (net, L), group in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if net <= 0:
            continue
        cur = [s for s in group if not s.fixed]
        if not cur:
            continue
        # pinned points: pads, vias of this net, fixed segment ends, arc ends
        pinned = set()
        for p in pads:
            if L in p.cu:
                pinned.add(_key((p.cx, p.cy)))
        for s in group:
            for e in (s.a, s.b):
                if any(L in p.cu and p.net == name_of(net) and Polygon(p.poly).buffer(0.01).contains(Point(e))
                       for p in pads):
                    pinned.add(_key(e))
        for (xy, r, n) in vias:
            pinned.add(_key(xy))
        for s in group:
            if s.fixed:
                pinned.add(_key(s.a)); pinned.add(_key(s.b))
        for s in arcs:
            if s.net == net and s.layer == L:
                pinned.add(_key(s.a)); pinned.add(_key(s.b))
        deg = defaultdict(list)
        for s in cur:
            deg[_key(s.a)].append(s); deg[_key(s.b)].append(s)
        for s in group:
            if s.fixed:
                deg[_key(s.a)].append(s); deg[_key(s.b)].append(s)
        seen = set()
        for s0 in cur:
            if s0.uid in seen:
                continue
            # grow a chain in both directions through degree-2 unpinned points
            chain = [s0]
            seen.add(s0.uid)
            pts = [s0.a, s0.b]
            for front in (True, False):
                while True:
                    pt = pts[0] if front else pts[-1]
                    k = _key(pt)
                    if k in pinned or len(deg[k]) != 2:
                        break
                    last = chain[0] if front else chain[-1]
                    nxt = [x for x in deg[k] if x is not last]
                    if len(nxt) != 1:
                        break
                    nxt = nxt[0]
                    if nxt.uid in seen or nxt.fixed or nxt.w != s0.w:
                        break
                    seen.add(nxt.uid)
                    far = nxt.b if _key(nxt.a) == k else nxt.a
                    if front:
                        chain.insert(0, nxt); pts.insert(0, far)
                    else:
                        chain.append(nxt); pts.append(far)
            if pts is None or len(pts) < 3:
                continue
            stats["chains"] += 1
            new = _simplify(pts, s0.w, L, net, c, name_of(net), static[L], live_segments(L), set(x.uid for x in chain), keep_in)
            if new is None or new == pts:
                continue
            for x in chain:
                removed.add(x.uid)
            for p, q in zip(new, new[1:]):
                added.append(Seg(p, q, s0.w, L, net, "new", seg_text(p, q, s0.w, L, net), False))
            stats["edits"] += 1
            stats["removed_turns"] += _turns(pts) - _turns(new)
    # write
    body = text
    for s in segs:
        if s.uid in removed:
            body = body.replace(s.text, "", 1)
    ins = "".join(s.text for s in added)
    k = body.rstrip().rfind(")")
    body = body[:k] + ins + body[k:]
    Path(dst).write_text(body)
    stats["segments_removed"] = len(removed)
    stats["segments_added"] = len(added)
    return stats


def _order(chain):
    """Points of a chain of segments in path order, or None if it is not a simple path."""
    ends = defaultdict(list)
    for s in chain:
        ends[_key(s.a)].append(s)
        ends[_key(s.b)].append(s)
    tips = [k for k, v in ends.items() if len(v) == 1]
    if len(tips) != 2 or any(len(v) > 2 for v in ends.values()):
        return None
    pt = tips[0]
    pts = [pt]
    used = set()
    pos = {}
    for s in chain:
        pos[(_key(s.a), id(s))] = s.a
        pos[(_key(s.b), id(s))] = s.b
    while True:
        nxt = [s for s in ends[pt] if id(s) not in used]
        if not nxt:
            break
        s = nxt[0]
        used.add(id(s))
        o = s.b if _key(s.a) == pt else s.a
        pt = _key(o)
        pts.append(o)
    if len(used) != len(chain):
        return None
    pts[0] = pos[(tips[0], id(chain[0]))] if False else pts[0]
    return [tuple(p) for p in pts]


def _clear(a, b, w, L, c, net_name, net_num, static, live, ignore, keep_in=None) -> bool:
    ls = LineString([a, b])
    hw = w / 2
    if keep_in is not None and not keep_in.buffer(-hw).contains(ls):
        return False
    reach = hw + c + 3.0
    box = ls.buffer(reach, 4)
    g, owner = static
    for geo, (kind, n) in zip(g, owner):
        if not geo.intersects(box):
            continue
        if (kind == "n" and n == net_name) or (kind == "i" and n == net_num):
            continue
        if geo.distance(ls) < hw + c - 1e-6:
            return False
    for s in live:
        if s.uid in ignore or s.net == net_num:
            continue
        if min(s.a[0], s.b[0]) > max(a[0], b[0]) + reach or max(s.a[0], s.b[0]) < min(a[0], b[0]) - reach:
            continue
        if min(s.a[1], s.b[1]) > max(a[1], b[1]) + reach or max(s.a[1], s.b[1]) < min(a[1], b[1]) - reach:
            continue
        if LineString([s.a, s.b]).distance(ls) < hw + s.w / 2 + c - 1e-6:
            return False
    return True


def _candidates(p, q):
    """0/45/90 degree replacements of p..q: the straight line and every two-segment dogleg."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    out = []
    if math.hypot(dx, dy) < 1e-6:
        return out
    ang = math.degrees(math.atan2(dy, dx)) % 45.0
    if min(ang, 45.0 - ang) < 0.3:
        out.append([p, q])
    for d1 in DIRS:
        for d2 in DIRS:
            det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
            if abs(det) < 1e-9:
                continue
            # p + t*d1 = q - u*d2
            t = (dx * (-d2[1]) - dy * (-d2[0])) / det
            u = (d1[0] * dy - d1[1] * dx) / det
            if t > 0.01 and u > 0.01:
                m = (round(p[0] + t * d1[0], 4), round(p[1] + t * d1[1], 4))
                out.append([p, m, q])
    return out


def _simplify(pts, w, L, net, c, net_name, static, live, ignore, keep_in=None):
    pts = list(pts)
    changed = False
    # merge collinear first
    pts = _merge(pts)
    for _ in range(200):
        n = len(pts)
        best = None
        for i in range(n - 1):
            for j in range(n - 1, i + 1, -1):
                old = pts[i:j + 1]
                for cand in _candidates(pts[i], pts[j]):
                    trial = pts[:i] + cand + pts[j + 1:]
                    gain = _turns(pts) - _turns(trial)
                    if gain <= 0 and not (gain == 0 and len(trial) < len(pts) and False):
                        continue
                    if _plen(trial) > _plen(pts) * SLACK + 1e-9:
                        continue
                    key = (gain, -_plen(trial))
                    if best is not None and key <= best[0]:
                        continue
                    if all(_clear(trial[k], trial[k + 1], w, L, c, net_name, net, static, live, ignore, keep_in)
                           for k in range(i, i + len(cand) - 1)):
                        best = (key, trial)
        if best is None:
            break
        pts = _merge(best[1])
        changed = True
    return pts if changed or len(pts) != len(_merge(list(pts))) else pts


def _merge(pts):
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        if _turn(out[-1], pts[k], pts[k + 1]) < 0.5:
            continue
        out.append(pts[k])
    out.append(pts[-1])
    return out
