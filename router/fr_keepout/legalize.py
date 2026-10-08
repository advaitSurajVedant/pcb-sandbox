"""Legalize pass: delete routed tracks/vias that cause shorts or copper clearance errors; never touch input copper.

Routed = a top-level segment/arc/via whose uuid is absent from the input board. Each pass runs kicad-cli DRC
(eval.drc under the input's project rules and the evaluator POLICY), collects the uuids of items named in the
copper-conflict violations, deletes the routed ones among them and rewrites the board. Up to `passes` passes or
until nothing routed is left to delete. Zone fills are not refreshed here (no refill op before e2): deleting a
track only enlarges the true fill, so stale fills stay conservative. A legally incomplete board beats an illegal one.
"""
from __future__ import annotations

from pathlib import Path

from eval import drc, geom, metrics, sexpr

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
