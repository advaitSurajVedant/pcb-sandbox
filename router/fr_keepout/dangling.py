"""Dangling-stub cleaner (pcb-bcw0 step 6, opt-in `--dangling-clean`; off = v34 output unchanged).

After the whole pipeline: run the scorer's DRC (eval.drc, project rules of the starter board), delete the routed
(uuid not in the input) tracks and vias that a track_dangling / via_dangling error names, repeat (a deletion can
expose the next stub of a chain). A dangling end carries no current, so no connection is lost; input copper is never
touched. Stops when no routed stub is named, after MAX_ROUNDS, or when the deadline would be passed.
"""
from __future__ import annotations

import time
from pathlib import Path

from eval import drc, geom, metrics, sexpr

TYPES = ("track_dangling", "via_dangling")
MAX_ROUNDS = 15
EST_S = 15.0  # a DRC round on a large board


def clean(out, rules_input, input_board, deadline: float, clock=time.monotonic) -> dict:
    """Edits `out` in place. rules_input: the board whose project files carry the rules; input_board: the starter."""
    out = Path(out)
    t0 = clock()
    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0}
    in_uuids = {u for c in geom.copper(sexpr.parse_file(input_board)) if (u := geom.uuid_of(c))}
    est = EST_S
    while info["rounds"] < MAX_ROUNDS:
        if clock() + est > deadline:
            info["by_deadline"] = True
            break
        t1 = clock()
        rep = drc.run(out, rules_from=rules_input, severity_overrides=metrics.POLICY, return_report=True)
        est = max(5.0, 1.5 * (clock() - t1))
        info["rounds"] += 1
        named = set()
        for v in rep["report"].get("violations") or []:
            if v.get("type") in TYPES and not drc._is_excluded(v):
                named |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
        kill = named - in_uuids
        info["left"] = len(named - kill)
        if not kill:
            break
        tree = sexpr.parse_file(out)
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in kill)]
        metrics._write(tree, out)
        info["deleted"] += len(kill)
    info["s"] = round(clock() - t0, 1)
    return info
