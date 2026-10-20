"""Free-space regions of a routed board (pcb-rrra, informational): how broken-up the leftover copper-free area is.

Per copper layer that carries a wire on either board of a pair: free = outline shrunk by c minus all copper
(pads, vias, wires; zones excluded) grown by c; usable = free opened by w/2.
regions = parts of free, usable_regions = parts of usable, sliver_share = (free - usable) / free.

    python3 scripts/free_space_regions.py [--only SUBSTR] [--limit N] [--out FILE]
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))

from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polygonize, unary_union  # noqa: E402

from eval import geom, layout, rulesets, sexpr  # noqa: E402


def _arc_pts(s, m, e, n=12):
    ax, ay = s
    bx, by = m
    cx, cy = e
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return [s, m, e]
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0, a1, a2 = (math.atan2(p[1] - uy, p[0] - ux) for p in (s, m, e))

    def ccw(a, b):
        return (b - a) % (2 * math.pi)

    sweep = ccw(a0, a2) if ccw(a0, a1) <= ccw(a0, a2) else -((a0 - a2) % (2 * math.pi))
    return [(ux + r * math.cos(a0 + sweep * i / n), uy + r * math.sin(a0 + sweep * i / n)) for i in range(n + 1)]


def outline(tree):
    """(polygon, how): Edge.Cuts polygon (largest, with holes) or the outline box."""
    lines = []
    for g in tree[1:]:
        if not (isinstance(g, list) and (sexpr.head(g) or "").startswith("gr_")):
            continue
        lay = sexpr.find(g, "layer")
        if lay is None or lay[1] != "Edge.Cuts":
            continue
        h = sexpr.head(g)
        try:
            if h == "gr_line":
                lines.append(LineString([geom.xy(g, "start"), geom.xy(g, "end")]))
            elif h == "gr_rect":
                (x0, y0), (x1, y1) = geom.xy(g, "start"), geom.xy(g, "end")
                lines.append(box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)).exterior)
            elif h == "gr_arc":
                lines.append(LineString(_arc_pts(geom.xy(g, "start"), geom.xy(g, "mid"), geom.xy(g, "end"))))
            elif h == "gr_circle":
                c, e = geom.xy(g, "center"), geom.xy(g, "end")
                lines.append(Point(c).buffer(math.hypot(e[0] - c[0], e[1] - c[1]), 32).exterior)
            elif h == "gr_poly":
                pts = [(float(p[1]), float(p[2])) for p in sexpr.find(g, "pts")[1:] if isinstance(p, list) and len(p) >= 3]
                lines.append(Polygon(pts).exterior)
        except (TypeError, ValueError, IndexError):
            continue
    polys = []
    if lines:
        try:
            polys = list(polygonize(unary_union(lines)))
        except Exception:
            polys = []
    if polys:
        polys.sort(key=lambda p: -p.area)
        return Polygon(polys[0].exterior, list(polys[0].interiors)), "edge_cuts"
    return box(*geom.outline_box(tree)), "outline_box"


def _vias(tree):
    out = []
    for c in geom.copper(tree):
        if sexpr.head(c) == "via":
            p, s = geom.xy(c, "at"), sexpr.find(c, "size")
            if p is not None and s is not None:
                out.append((p[0], p[1], float(s[1])))
    return out


def layers_of(tree):
    return {w[5] for w in layout.wires_and_vias(tree)[0]}


def _n(g):
    return 0 if g.is_empty else len(getattr(g, "geoms", [g]))


def board_numbers(tree, c: float, w: float, layers) -> dict:
    out, how = outline(tree)
    wires = layout.wires_and_vias(tree)[0]
    pads = rulesets.read_pads(tree)[0]
    vias = _vias(tree)
    inner = out.buffer(-c)
    reg = ureg = 0
    fa = ua = 0.0
    for L in sorted(layers):
        items = [LineString([(a[0], a[1]), (a[2], a[3])]).buffer(a[4] / 2, 4) for a in wires if a[5] == L]
        items += [Point(x, y).buffer(d / 2, 8) for x, y, d in vias]
        items += [Polygon(p.poly) for p in pads if L in p.cu and len(p.poly) >= 3]
        cu = unary_union(items).buffer(c, 8) if items else Polygon()
        free = inner.difference(cu)
        use = free.buffer(-w / 2).buffer(w / 2)
        reg += _n(free)
        ureg += _n(use)
        fa += free.area
        ua += use.area
    return {"regions": reg, "usable_regions": ureg, "free_mm2": round(fa, 3),
            "sliver_share": round((fa - ua) / fa, 6) if fa else 0.0, "outline": how}


def run_pair(designer_path, routed_paths, c, w):
    trees = [sexpr.parse_file(p) for p in [designer_path, *routed_paths]]
    allL = set().union(*[layers_of(t) for t in trees])
    return [board_numbers(t, c, w, allL) | {"wasted_mm2": layout.numbers(t, c, 1)["wasted_mm2"]} for t in trees]


def main(argv=None) -> int:
    import argparse

    import e9_dev_gain as g
    from eval import connectivity

    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="runs/builder/pcb-rrra/free_space.json")
    a = ap.parse_args(argv)

    def base(n):
        return ROOT / f"runs/eval/fr-keepout@v34-e9-r{n}/dev-v2-rs"

    rows = {}
    for n in (1, 2, 3):
        with open(base(n) / "results.jsonl") as fh:
            rows[n] = {r["board"]: r for r in map(json.loads, fh)}
    ids = sorted(b for b in rows[1] if all(b in rows[n] and g.clean(rows[n][b]) for n in (1, 2, 3)))
    if a.only:
        ids = [b for b in ids if a.only in b]
    if a.limit:
        ids = ids[:a.limit]
    res = {}
    outp = ROOT / a.out
    outp.parent.mkdir(parents=True, exist_ok=True)
    for b in ids:
        t0 = time.time()
        rules = json.loads((ROOT / "eval/suites/rs/dev-v2-rs" / b / "input.rules.json").read_text())
        c = layout.c_of(rules)
        w = float(rules["board_rules"]["min_track_width"]["value"])
        paths = [base(n) / b / "s0/routed.kicad_pcb" for n in (1, 2, 3)]
        r = run_pair(connectivity.raw_board(b), paths, c, w)
        res[b] = {"c": c, "w": w, "designer": r[0], "runs": r[1:], "seconds": round(time.time() - t0, 1)}
        outp.write_text(json.dumps(res, indent=0))
    print(json.dumps({"boards": len(res), "out": str(outp)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
