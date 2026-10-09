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
BATCH = True  # v20 (pcb-lhd)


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


BATCH_CAP = 40
BATCH_PAD_TRACKS = False  # pad tracks ignore other-net copper (made a short on flat_hierarchy); vias only
PAD_REACH = 4.0        # mm: longest pad-to-fill track a batch adds
_LAYER = {"top_copper": "F.Cu", "bottom_copper": "B.Cu"}
_PADITEM = re.compile(r"^(PTH|SMD|NPTH)? ?[Pp]ad ")
_UUID_ITEM = re.compile(r"\(uuid \"([^\"]+)\"\)")


def batch_keep(before: tuple, after: tuple) -> bool:
    """Batch gate: same rule as keep_via on the net gate score (unconnected must drop, shorts/errors must not rise)."""
    return keep_via(before, after)


def pad_zone_pairs(report: dict) -> list[dict]:
    """Unconnected pairs of (through-hole pad, zone fragment) of one net: {net, pad:(x,y), layer}. SMD pads are
    skipped (their copper layer is not in the report)."""
    out = []
    for u in report.get("unconnected_items") or []:
        its = u.get("items", [])
        if len(its) != 2:
            continue
        z = [i for i in its if (i.get("description") or "").startswith("Zone")]
        pd = [i for i in its if (i.get("description") or "").startswith("PTH pad")]
        if len(z) != 1 or len(pd) != 1:
            continue
        zm = _ZONE_ITEM.search(z[0]["description"])
        pm = re.search(r"\[([^\]]*)\]", pd[0]["description"])
        if not zm or not pm or zm.group(1) != pm.group(1) or "pos" not in pd[0]:
            continue
        out.append({"net": zm.group(1), "pad": (pd[0]["pos"]["x"], pd[0]["pos"]["y"]),
                    "layer": _LAYER.get(zm.group(2), zm.group(2)),
                    "zone": (z[0]["pos"]["x"], z[0]["pos"]["y"]) if "pos" in z[0] else None})
    return out


def _add_track(text: str, a, b, width: float, layer: str, net_id: str) -> tuple[str, str]:
    u = str(uuid.uuid4())
    s = (f'\t(segment\n\t\t(start {a[0]:.4f} {a[1]:.4f})\n\t\t(end {b[0]:.4f} {b[1]:.4f})\n\t\t(width {width})\n'
         f'\t\t(layer "{layer}")\n\t\t(net {net_id})\n\t\t(uuid "{u}")\n\t)\n')
    cut = text.rstrip().rfind(")")
    return text[:cut] + s + text[cut:], u


def pad_track(f: dict[str, list[Polygon]], layer: str, pad, width: float, zone=None):
    """Shortest straight segment from `pad` to the nearest fill polygon of `layer`, ending `width/2 + MARGIN` inside
    it; None when the fill is farther than PAD_REACH or the pad already lies inside the fill."""
    from shapely.ops import nearest_points
    polys = f.get(layer) or []
    if not polys:
        return None
    pt = Point(pad)
    if zone is not None:   # only the fragment the report names (the one nearest its position)
        zp = Point(zone)
        polys = [min(polys, key=lambda g: g.distance(zp))]
    inner = [g.buffer(-(width / 2 + MARGIN)) for g in polys]
    inner = [g for g in inner if not g.is_empty]
    if not inner:
        return None
    tgt = unary_union(inner)
    if tgt.distance(pt) > PAD_REACH or tgt.contains(pt):
        return None
    q = nearest_points(tgt, pt)[0]
    return (q.x, q.y)


def netclass_width(pro_path, minima: dict) -> float:
    """Default netclass track width from the .kicad_pro, never below the board minimum."""
    import json
    try:
        cl = json.loads(Path(pro_path).read_text())["net_settings"]["classes"]
        w = float(next(c for c in cl if c.get("name") == "Default")["track_width"])
    except (OSError, ValueError, KeyError, StopIteration, TypeError):
        w = 0.0
    return max(w, minima.get("min_track_width", 0), 0.1)


def _score_report(path, input_board, work) -> tuple[tuple, dict]:
    r = drc.run(path, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    if r["unconnected"] >= metrics.UNCONNECTED_CAP:
        return reroute._score(path, input_board, work), r["report"]
    return reroute.gate_score(r, r["unconnected"]), r["report"]


def _drop(text: str, ids: set[str]) -> str:
    """Remove the top-level (via ...) / (segment ...) blocks whose uuid is in `ids`."""
    out, i = [], 0
    for m in re.finditer(r"\n\t\((via|segment)\b", text):
        s = m.start() + 1
        e = text.find("\n\t)\n", s)
        if e < 0:
            continue
        e += 4
        mu = _UUID_ITEM.search(text, s, e)
        if mu and mu.group(1) in ids:
            out.append(text[i:s])
            i = e + 1
    out.append(text[i:])
    return "".join(out)


def batch(out, input_board, rep: dict, best: tuple, deadline: float, work: Path) -> dict:
    """v20 (pcb-lhd): add a via per zone-zone pair and a track per pad-zone pair at once, refill, score; drop the
    added items that DRC names in an error, refill, score again. Edits `out` only when batch_keep holds."""
    out, input_board = Path(out), Path(input_board)
    info = {"added": 0, "dropped": 0, "kept": False}
    text = out.read_text()
    minima = keepout.board_minima(input_board.with_suffix(".kicad_pro"))
    size, drill = via_spec(text, minima)
    width = netclass_width(input_board.with_suffix(".kicad_pro"), minima)
    allf = fills(text)
    ids: set[str] = set()
    present = [(float(a), float(b)) for a, b in re.findall(r"\(via\s*\(at ([-\d.]+) ([-\d.]+)\)", text)]
    net_id = {m.group(2): m.group(1) for m in re.finditer(r"\(zone\s*\(net (\d+)\)\s*\(net_name \"([^\"]*)\"\)", text)}
    need = Counter(n for n, _, _ in zone_pairs(rep))
    for net, k in need.items():
        if net not in allf or net not in net_id:
            continue
        for (x, y, _r) in candidates(allf[net], size / 2 + MARGIN, present)[:k]:
            if info["added"] >= BATCH_CAP:
                break
            before = len(text)
            text = _add_via(text, x, y, size, drill, net_id[net])
            ids.add(_UUID_ITEM.findall(text[before - 1:])[-1])
            present.append((x, y))
            info["added"] += 1
    for pz in (pad_zone_pairs(rep) if BATCH_PAD_TRACKS else []):
        if info["added"] >= BATCH_CAP or pz["net"] not in allf or pz["net"] not in net_id:
            continue
        q = pad_track(allf[pz["net"]], pz["layer"], pz["pad"], width, pz.get("zone"))
        if q:
            text, u = _add_track(text, pz["pad"], q, width, pz["layer"], net_id[pz["net"]])
            ids.add(u)
            info["added"] += 1
    if not ids:
        return info
    cand = out.with_name(out.stem + "-batch.kicad_pcb")
    try:
        cand.write_text(text)
        kicad_py.run("refill", cand, cand)
        sc, report = _score_report(cand, input_board, work)
        bad = {u for e in (report.get("violations") or []) for i in e.get("items", []) for u in [i.get("uuid")] if u in ids}
        info["score_all"] = sc
        if bad:
            cand.write_text(_drop(cand.read_text(), bad))
            kicad_py.run("refill", cand, cand)
            sc2, _ = _score_report(cand, input_board, work)
            info["dropped"] = len(bad)
            if batch_keep(best, sc2) or not batch_keep(best, sc):
                sc = sc2
            else:
                cand.write_text(text)   # the full batch scored better than the pruned one
                kicad_py.run("refill", cand, cand)
        info["score"] = sc
        if batch_keep(best, sc):
            cand.replace(out)
            info["kept"] = True
    except (kicad_py.KicadPyError, drc.DRCError, OSError) as e:
        info["error"] = str(e)[:120]
    cand.unlink(missing_ok=True)
    return info


def stitch(out, input_board, deadline: float, work: Path | None = None) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns {zone_pairs, tried, added, before, after}."""
    out, input_board = Path(out), Path(input_board)
    work = work or out.parent
    t_start = time.monotonic()
    r0 = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    best = reroute._score(out, input_board, work)
    t_round = time.monotonic() - t_start + 3.0   # one DRC + score plus a refill allowance
    info = {"zone_pairs": len(zone_pairs(r0["report"])), "tried": 0, "added": 0, "before": best[1], "vias": []}
    if not info["zone_pairs"] and not (BATCH and BATCH_PAD_TRACKS and pad_zone_pairs(r0["report"])):
        info["after"] = best[1]
        return info
    minima = keepout.board_minima(input_board.with_suffix(".kicad_pro"))
    cand = out.with_name(out.stem + "-stitch.kicad_pcb")
    rep = r0["report"]
    # v20: one batch first, when two refill+score rounds fit in the time left (a round costs about as much as t_round)
    if BATCH and time.monotonic() + 3 * t_round < deadline:
        b = batch(out, input_board, rep, best, deadline, work)
        info["batch"] = b
        if b["kept"]:
            best = b["score"]
            rep = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)["report"]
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
