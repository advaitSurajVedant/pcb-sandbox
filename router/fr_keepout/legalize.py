"""Legalize pass: delete routed tracks/vias that cause shorts or copper clearance errors; never touch input copper.

Routed = a top-level segment/arc/via whose uuid is absent from the input board. Each pass runs kicad-cli DRC
(eval.drc under the input's project rules and the evaluator POLICY), collects the uuids of items named in the
copper-conflict violations, deletes the routed ones among them and rewrites the board. Up to `passes` passes or
until nothing routed is left to delete. Zone fills are not refreshed here (no refill op before e2): deleting a
track only enlarges the true fill, so stale fills stay conservative. A legally incomplete board beats an illegal one.
"""
from __future__ import annotations

import math
import os
import re
from pathlib import Path

from eval import drc, geom, kicad_py, metrics, sexpr

CONFLICT_TYPES = frozenset({"shorting_items", "tracks_crossing", "clearance", "hole_clearance",
                            "copper_edge_clearance", "track_dangling", "via_dangling"})
# v10 (pcb-vgt): routed copper under a foreign-net mask aperture (logo graphics, mask-only pads). The evaluator
# prunes copper for these; deleting just the bridging track here lets the reroute pass reconnect around it.
MASK_BRIDGE = True
MASK_BOX = 1.5  # keepout half-size (mm) around each foreign mask-aperture item, on the track's copper layer


LOCKED: set = set()  # E289 (--lane-keep): geometry keys of lane segments; they win clashes with foreign routed copper


def seg_key(c):
    """(layer, sorted rounded endpoints) of a segment node, else None."""
    if sexpr.head(c) != "segment":
        return None
    a, b, ly = geom.xy(c, "start"), geom.xy(c, "end"), sexpr.find(c, "layer")
    if a is None or b is None or ly is None:
        return None
    pa, pb = (round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3))
    return (str(ly[1]), min(pa, pb), max(pa, pb))


LOCKED_VIAS: set = set()  # E487 (E487_LOCK_BUS=1): (x, y) rounded to 3 decimals of locked bus vias


def via_key(c):
    if sexpr.head(c) != "via":
        return None
    a = geom.xy(c, "at")
    return None if a is None else (round(a[0], 3), round(a[1], 3))


def locked_uuids(tree) -> set:
    if not LOCKED and not LOCKED_VIAS:
        return set()
    return {u for c in tree if (u := geom.uuid_of(c)) and ((seg_key(c) in LOCKED if LOCKED else False)
                                                          or (via_key(c) in LOCKED_VIAS if LOCKED_VIAS else False))}


def _uuids(tree) -> set[str]:
    return {u for c in geom.copper(tree) if (u := geom.uuid_of(c))}


def _segments_only() -> bool:
    """E156 switch: a clearance violation removes only the later-laid routed item it names."""
    return os.environ.get("PCB_LEGALIZE_SEGMENTS") == "1"


def offenders(report: dict, routed: set[str], order: dict[str, int] | None = None, locked: set | None = None) -> set[str]:
    """Routed item uuids named by a conflict violation (excluded ones skipped).

    With PCB_LEGALIZE_SEGMENTS=1 and `order` (uuid -> position in the board file), a clearance-type violation
    naming several routed items removes only the last-laid one; shorts and dangling stay as before."""
    out = set()
    seg = _segments_only() and order is not None
    for v in report.get("violations") or []:
        if v.get("type") not in CONFLICT_TYPES or drc._is_excluded(v):
            continue
        hit = [it["uuid"] for it in v.get("items") or [] if it.get("uuid") in routed]
        if locked and v.get("type") not in ("track_dangling", "via_dangling"):
            hit = [u for u in hit if u not in locked] or hit  # E289: the lane wins; only lane-vs-lane/input removes lane
        elif locked:  # E291: a locked lane is never deleted as dangling (its Freerouting stub may be gone)
            hit = [u for u in hit if u not in locked]
        if seg and len(hit) > 1 and v.get("type") in ("clearance", "tracks_crossing", "hole_clearance"):
            hit = [max(hit, key=lambda u: order.get(u, -1))]
        out.update(hit)
    if MASK_BRIDGE:
        out |= mask_offenders(report, routed)[0]
    return out


def mask_offenders(report: dict, routed: set[str]) -> tuple[set[str], list[dict]]:
    """(routed uuids, keepout spots) for solder_mask_bridge violations."""
    out, spots = set(), []
    for v in report.get("violations") or []:
        if v.get("type") != "solder_mask_bridge" or drc._is_excluded(v):
            continue
        layer = "B.Cu" if "rear" in (v.get("description") or "").lower() else "F.Cu"
        items = v.get("items") or []
        hit = [it for it in items if it.get("uuid") in routed]
        out |= {it["uuid"] for it in hit}
        if hit:
            for it in items:
                if it.get("uuid") not in routed and it.get("pos"):
                    x, y = it["pos"]["x"], it["pos"]["y"]
                    spots.append({"layer": layer, "box": (x - MASK_BOX, y - MASK_BOX, x + MASK_BOX, y + MASK_BOX)})
    return out, spots


def legalize(board, input_board, passes: int = 3) -> dict:
    """Edit `board` in place. Returns {passes, deleted, history:[{errors, shorts, deleted}]}."""
    board, input_board = Path(board), Path(input_board)
    base = _uuids(sexpr.parse_file(input_board))
    hist, total, spots = [], 0, []
    for _ in range(passes):
        r = drc.run(board, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        tree = sexpr.parse_file(board)
        routed = _uuids(tree) - base
        order = {u: i for i, c in enumerate(tree) if (u := geom.uuid_of(c))}
        bad = offenders(r["report"], routed, order, locked_uuids(tree))
        if MASK_BRIDGE:
            spots += mask_offenders(r["report"], routed)[1]
        hist.append({"errors": r["errors"], "shorts": r["shorts"], "deleted": len(bad)})
        if not bad:
            break
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad)]
        board.write_text(sexpr.dump(tree))
        total += len(bad)
    return {"passes": len(hist), "deleted": total, "history": hist, "spots": spots}


# v7 (pcb-q5i), v8 (pcb-53v: SES edit + import-ses, since the refill op is not in e1): starved_thermal. Freerouting routes through the thermal-spoke area of GND-zone pads; the evaluator
# then strips the whole fill of the zone named in the error and every pad relying on it counts unconnected.
# Fix: for each starved pad delete routed copper on the zone layer within R of the pad centre (R grows per
# round), refill the zones, repeat. Losing the few connections beats losing the whole fill.
STARVED_RADII = (1.6, 2.6, 4.0)
_LAYER = re.compile(r"\(layer ([^;)]+)[;)]")


def _cu_layer(name: str) -> str | None:
    n = name.strip()
    if n.endswith(".Cu"):
        return n
    low = n.lower()
    if any(k in low for k in ("bottom", "back")):
        return "B.Cu"
    if any(k in low for k in ("top", "front")):
        return "F.Cu"
    return None


def _dist(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def starved_pads(report: dict) -> list[tuple[float, float, str | None]]:
    out = []
    for v in report.get("violations") or []:
        if v.get("type") != "starved_thermal" or drc._is_excluded(v):
            continue
        m = _LAYER.search(v.get("description") or "")
        layer = _cu_layer(m.group(1)) if m else None
        for it in v.get("items") or []:
            if "pad" in (it.get("description") or "").lower() and it.get("pos"):
                out.append((it["pos"]["x"], it["pos"]["y"], layer))
    return out


def _balanced_end(text: str, start: int) -> int:
    depth, i = 0, start
    while i < len(text):
        c = text[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(text)


_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def filter_ses(text: str, pads, radius: float) -> tuple[str, int]:
    """Drop SES wires/vias on a starved pad's layer (vias: any layer) within `radius` mm of the pad centre.
    SES coordinates: 'resolution um N' -> N units per um; y is the board y negated. Returns (text, n_dropped)."""
    m = re.search(r"\(resolution\s+um\s+(\d+)\)", text)
    if not m or not pads:
        return text, 0
    k = int(m.group(1)) * 1000.0  # units per mm
    out, pos, n = [], 0, 0
    for mm in re.finditer(r"\((wire|via)\b", text):
        if mm.start() < pos:
            continue
        end = _balanced_end(text, mm.start())
        body = text[mm.start():end]
        if mm.group(1) == "wire":
            pm = re.search(r"\(path\s+(\"[^\"]*\"|\S+)\s+[\d.]+\s+([^)]*)\)", body)
            if not pm:
                continue
            lay = _cu_layer(pm.group(1).strip('"'))  # SES uses DSN names (top_copper) or KiCad names
            nums = [float(x) for x in _NUM.findall(pm.group(2))]
            pts = [(nums[j] / k, -nums[j + 1] / k) for j in range(0, len(nums) - 1, 2)]
        else:
            vm = re.match(r"\(via\s+(?:\"[^\"]*\"|\S+)\s+(-?[\d.]+)\s+(-?[\d.]+)", body)
            if not vm:
                continue
            lay, pts = None, [(float(vm.group(1)) / k, -float(vm.group(2)) / k)]
        hit = False
        for (px, py, layer) in pads:
            if lay and layer and lay != layer:
                continue
            d = min(_dist((px, py), a, b) for a, b in zip(pts, pts[1:])) if len(pts) > 1 else 1e9
            d = min(d, *[math.hypot(px - q[0], py - q[1]) for q in pts])
            if d <= radius:
                hit = True
                break
        if hit:
            out.append(text[pos:mm.start()])
            pos = end
            n += 1
    out.append(text[pos:])
    return "".join(out), n


def clear_starved(out, base_board, ses, input_board, rounds: int = len(STARVED_RADII)) -> dict:
    """v8 (e1 ops only). `base_board` = the unrouted board the SES was made for; `ses` = Freerouting session.
    Each round: DRC `out`; for starved pads drop nearby SES wires/vias (radius grows per round, cumulative on the
    SES copy) and re-run import-ses (it refills all zones) into `out`. Returns {rounds, deleted, history}."""
    out, input_board, ses = Path(out), Path(input_board), Path(ses)
    cur = ses.with_name(ses.stem + "-starved.ses")
    cur.write_text(ses.read_text())
    hist, total, spots = [], 0, []
    for i in range(rounds):
        r = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        pads = starved_pads(r["report"])
        if not pads:
            hist.append({"starved": 0, "deleted": 0})
            break
        txt, n = filter_ses(cur.read_text(), pads, STARVED_RADII[i])
        if n:
            spots += [{"layer": f"{lay}", "box": (x - STARVED_RADII[i], y - STARVED_RADII[i],
                                                  x + STARVED_RADII[i], y + STARVED_RADII[i])}
                      for (x, y, lay) in pads if lay]
        hist.append({"starved": len(pads), "deleted": n})
        if not n:
            continue
        cur.write_text(txt)
        kicad_py.run("import-ses", base_board, cur, out)
        total += n
    return {"rounds": len(hist), "deleted": total, "history": hist, "spots": spots}
