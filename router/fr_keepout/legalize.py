"""Legalize pass: delete routed tracks/vias that cause shorts or copper clearance errors; never touch input copper.

Routed = a top-level segment/arc/via whose uuid is absent from the input board. Each pass runs kicad-cli DRC
(eval.drc under the input's project rules and the evaluator POLICY), collects the uuids of items named in the
copper-conflict violations, deletes the routed ones among them and rewrites the board. Up to `passes` passes or
until nothing routed is left to delete. Zone fills are not refreshed here (no refill op before e2): deleting a
track only enlarges the true fill, so stale fills stay conservative. A legally incomplete board beats an illegal one.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

from eval import drc, geom, kicad_py, metrics, sexpr

CONFLICT_TYPES = frozenset({"shorting_items", "tracks_crossing", "clearance", "hole_clearance",
                            "copper_edge_clearance", "track_dangling", "via_dangling"})


def _uuids(tree) -> set[str]:
    return {u for c in geom.copper(tree) if (u := geom.uuid_of(c))}


def offenders(report: dict, routed: set[str]) -> set[str]:
    """Routed item uuids named by a conflict violation (excluded ones skipped)."""
    out = set()
    for v in report.get("violations") or []:
        if v.get("type") not in CONFLICT_TYPES or drc._is_excluded(v):
            continue
        for it in v.get("items") or []:
            if it.get("uuid") in routed:
                out.add(it["uuid"])
    return out


def legalize(board, input_board, passes: int = 3) -> dict:
    """Edit `board` in place. Returns {passes, deleted, history:[{errors, shorts, deleted}]}."""
    board, input_board = Path(board), Path(input_board)
    base = _uuids(sexpr.parse_file(input_board))
    hist, total = [], 0
    for _ in range(passes):
        r = drc.run(board, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        tree = sexpr.parse_file(board)
        routed = _uuids(tree) - base
        bad = offenders(r["report"], routed)
        hist.append({"errors": r["errors"], "shorts": r["shorts"], "deleted": len(bad)})
        if not bad:
            break
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad)]
        board.write_text(sexpr.dump(tree))
        total += len(bad)
    return {"passes": len(hist), "deleted": total, "history": hist}


# v7 (pcb-q5i): starved_thermal. Freerouting routes through the thermal-spoke area of GND-zone pads; the evaluator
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


def clear_starved(board, input_board, rounds: int = len(STARVED_RADII)) -> dict:
    """Edit `board` in place (routed items only). Returns {rounds, deleted, history:[{starved, deleted}]}."""
    board, input_board = Path(board), Path(input_board)
    base = _uuids(sexpr.parse_file(input_board))
    hist, total = [], 0
    for i in range(rounds):
        r = drc.run(board, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        pads = starved_pads(r["report"])
        if not pads:
            hist.append({"starved": 0, "deleted": 0})
            break
        tree = sexpr.parse_file(board)
        bad = set()
        for c in geom.copper(tree):
            u = geom.uuid_of(c)
            if not u or u in base:
                continue
            pts = geom.end_points(c) if sexpr.head(c) != "arc" else geom.copper_points(c)
            for (px, py, layer) in pads:
                lay = geom.layers_of(c)
                if layer and lay and lay[0] not in ("*.Cu", layer):
                    continue
                d = min(_dist((px, py), pts[0], pts[-1]), *[math.hypot(px - q[0], py - q[1]) for q in pts]) if pts else 1e9
                if d <= STARVED_RADII[i]:
                    bad.add(u)
                    break
        hist.append({"starved": len(pads), "deleted": len(bad)})
        if not bad:
            break
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad)]
        board.write_text(sexpr.dump(tree))
        kicad_py.run("refill", board, board)
        total += len(bad)
    return {"rounds": len(hist), "deleted": total, "history": hist}
