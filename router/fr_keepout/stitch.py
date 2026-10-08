"""v16 (pcb-kpn): stitch same-net zone fills across layers with a through via.

Freerouting cannot join zones: a GND fill on F.Cu and another on B.Cu stay unconnected (or a fill splits into
islands). For each net that DRC reports with zone-to-zone unconnected pairs, put one through via at the centre of the
maximum inscribed circle of each piece of (fill on layer A) ∩ (fill on layer B) shrunk by the via radius + margin, so the
via copper lies inside both fills (the fills already keep clear of other nets). Refill, then keep the via only if
the referee-style gate score improves (see keep_via); otherwise remove it.
"""
from __future__ import annotations

import re
import time
import uuid
from collections import Counter
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely import maximum_inscribed_circle
from shapely.ops import unary_union

from eval import drc, kicad_py, metrics
from router.fr_keepout import keepout, reroute

_ZONE_ITEM = re.compile(r"Zone \[([^\]]*)\] on (\S+?)(?:,|$)")
_FILL = re.compile(r'\(filled_polygon\s*\(layer "([^"]+)"\)\s*\(pts(.*?\))\s*\)', re.S)
_XY = re.compile(r"\(xy ([-\d.e]+) ([-\d.e]+)\)")
MARGIN = 0.15          # mm beyond the via radius kept inside both fills
MAX_TRIES = 12
SEPARATION = 2.0       # mm: no candidate closer than this to a via already tried or present for the net
POLE_TOL = 0.05


def zone_pairs(report: dict) -> list[tuple[str, str, str]]:
    """(net, layer a, layer b) for each unconnected pair whose two items are both zones of one net."""
    out = []
    for u in report.get("unconnected_items") or []:
        ms = [_ZONE_ITEM.search(i.get("description") or "") for i in u.get("items", [])]
        if len(ms) == 2 and all(ms) and ms[0].group(1) == ms[1].group(1):
            out.append((ms[0].group(1), ms[0].group(2), ms[1].group(2)))
    return out


def fills(text: str) -> dict[str, dict[str, list[Polygon]]]:
    """{net name: {layer: [fill polygons]}} from the filled_polygon blocks of each zone."""
    res: dict[str, dict[str, list[Polygon]]] = {}
    for zm in re.finditer(r"\n\t\(zone\b", text):
        end = text.find("\n\t(zone", zm.end())
        blk = text[zm.start(): end if end > 0 else len(text)]
        nm = re.search(r'\(net_name "([^"]*)"\)', blk)
        if not nm:
            continue
        for lay, pts in _FILL.findall(blk):
            xy = [(float(a), float(b)) for a, b in _XY.findall(pts)]
            if len(xy) >= 3:
                p = Polygon(xy).buffer(0)
                if not p.is_empty:
                    res.setdefault(nm.group(1), {}).setdefault(lay, []).append(p)
    return res


def via_spec(text: str, minima: dict) -> tuple[float, float]:
    """Most common existing via (size, drill), else 0.8/0.4 raised to the board minimum diameter."""
    vs = Counter(re.findall(r"\(via\s*\(at [^)]*\)\s*\(size ([\d.]+)\)\s*\(drill ([\d.]+)\)", text))
    if vs:
        s, d = vs.most_common(1)[0][0]
        return float(s), float(d)
    s = max(0.8, minima.get("min_via_diameter", 0))
    return s, round(s / 2, 3)


def candidates(f: dict[str, list[Polygon]], radius: float, avoid: list[tuple[float, float]]) -> list[tuple[float, float, float]]:
    """(x, y, inscribed radius) for each piece of the layer-pair overlaps, shrunk by `radius`; best first."""
    layers = sorted(f)
    out = []
    for i, a in enumerate(layers):
        for b in layers[i + 1:]:
            ov = unary_union(f[a]).intersection(unary_union(f[b])).buffer(-radius)
            if ov.is_empty:
                continue
            for g in getattr(ov, "geoms", [ov]):
                if g.geom_type != "Polygon" or g.is_empty:
                    continue
                line = maximum_inscribed_circle(g, POLE_TOL)  # polylabel returned a poor point on some squares
                p = Point(line.coords[0])
                r = line.length
                if all((p.x - ax) ** 2 + (p.y - ay) ** 2 >= SEPARATION ** 2 for ax, ay in avoid):
                    out.append((p.x, p.y, r))
    return sorted(set(out), key=lambda c: -c[2])


def keep_via(before: tuple, after: tuple) -> bool:
    """Gate scores are (shorts, unconnected, errors). Keep when unconnected drops, shorts do not rise, no new error."""
    return after[0] <= before[0] and after[1] < before[1] and after[2] <= before[2]


def _add_via(text: str, x: float, y: float, size: float, drill: float, net_id: str) -> str:
    v = (f'\t(via\n\t\t(at {x:.4f} {y:.4f})\n\t\t(size {size})\n\t\t(drill {drill})\n\t\t(layers "F.Cu" "B.Cu")\n'
         f'\t\t(net {net_id})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
    cut = text.rstrip().rfind(")")
    return text[:cut] + v + text[cut:]


def stitch(out, input_board, deadline: float, work: Path | None = None) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns {zone_pairs, tried, added, before, after}."""
    out, input_board = Path(out), Path(input_board)
    work = work or out.parent
    r0 = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    best = reroute._score(out, input_board, work)
    info = {"zone_pairs": len(zone_pairs(r0["report"])), "tried": 0, "added": 0, "before": best[1], "vias": []}
    if not info["zone_pairs"]:
        info["after"] = best[1]
        return info
    minima = keepout.board_minima(input_board.with_suffix(".kicad_pro"))
    cand = out.with_name(out.stem + "-stitch.kicad_pcb")
    rep = r0["report"]
    failed: dict[str, list[tuple[float, float]]] = {}
    last = 0.0  # 1.5 x the duration of the latest trial: no trial starts that would overrun the deadline
    while info["tried"] < MAX_TRIES and zone_pairs(rep):
        text = out.read_text()
        size, drill = via_spec(text, minima)
        allf = fills(text)
        progressed = False
        for net in dict.fromkeys(n for n, _, _ in zone_pairs(rep)):
            m = re.search(r"\(zone\s*\(net (\d+)\)\s*\(net_name \"" + re.escape(net) + r"\"\)", text)
            if not m or net not in allf:
                continue
            present = [(float(a), float(b)) for a, b in re.findall(r"\(via\s*\(at ([-\d.]+) ([-\d.]+)\)", text)]
            for (x, y, _r) in candidates(allf[net], size / 2 + MARGIN, present + failed.get(net, [])):
                if info["tried"] >= MAX_TRIES or time.monotonic() + last > deadline:
                    info["timeout"] = time.monotonic() + last > deadline
                    break
                t1 = time.monotonic()
                cand.write_text(_add_via(text, x, y, size, drill, m.group(1)))
                info["tried"] += 1
                try:
                    kicad_py.run("refill", cand, cand)
                    sc = reroute._score(cand, input_board, work)
                except (kicad_py.KicadPyError, drc.DRCError, OSError) as e:  # a failed trial never costs the board
                    info["error"] = str(e)[:120]
                    sc = None
                last = (time.monotonic() - t1) * 1.5
                if sc is None:
                    failed.setdefault(net, []).append((x, y))
                    continue
                if keep_via(best, sc):
                    cand.replace(out)
                    best = sc
                    info["added"] += 1
                    info["vias"].append([round(x, 3), round(y, 3), net])
                    progressed = True
                    break
                failed.setdefault(net, []).append((x, y))
            if progressed:
                break
        if not progressed:
            break
        rep = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)["report"]
    cand.unlink(missing_ok=True)
    info["after"] = best[1]
    return info
