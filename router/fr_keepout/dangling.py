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


def clean(out, rules_input, input_board, deadline: float, clock=time.monotonic, keep_connected: bool = False,
          run_drc=None) -> dict:
    """Edits `out` in place. rules_input: the board whose project files carry the rules; input_board: the starter."""
    out = Path(out)
    t0 = clock()
    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0}
    run_drc = run_drc or (lambda: drc.run(out, rules_from=rules_input, severity_overrides=metrics.POLICY,
                                          return_report=True))
    # pcb-7ji9 (v42, opt-in): a round whose deletions raise the open-connection count is undone and its items are
    # never deleted again. backup = file bytes before the last unverified round; prev_opens = opens before it.
    guard = {"rounds": 0, "undone": 0, "opens_before": None, "opens_after": None}
    backup = None
    prev_opens = None
    protected: set = set()
    last_round: set = set()
    in_uuids = {u for c in geom.copper(sexpr.parse_file(input_board)) if (u := geom.uuid_of(c))}
    est = EST_S
    while info["rounds"] < MAX_ROUNDS or (keep_connected and backup is not None):
        if clock() + est > deadline:
            info["by_deadline"] = True
            break
        t1 = clock()
        rep = run_drc()
        est = max(5.0, 1.5 * (clock() - t1))
        info["rounds"] += 1
        if keep_connected:
            opens = rep.get("unconnected")
            if guard["opens_before"] is None:
                guard["opens_before"] = opens
            if backup is not None and opens is not None and prev_opens is not None and opens > prev_opens:
                out.write_bytes(backup)  # undo the round that opened a connection
                info["deleted"] -= len(last_round)
                protected |= last_round
                guard["undone"] += 1
                opens = prev_opens
                rep = None
            backup = None
            prev_opens = opens
            guard["opens_after"] = opens
            if rep is None:  # board restored: look again, now without the protected items
                rep = run_drc()
                guard["rounds"] += 1
            guard["rounds"] += 1
            if info["rounds"] > MAX_ROUNDS:
                break
        named = set()
        for v in rep["report"].get("violations") or []:
            if v.get("type") in TYPES and not drc._is_excluded(v):
                named |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
        kill = named - in_uuids - protected
        info["left"] = len(named - kill)
        if not kill:
            break
        if keep_connected:
            backup = out.read_bytes()
            last_round = set(kill)
        tree = sexpr.parse_file(out)
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in kill)]
        metrics._write(tree, out)
        info["deleted"] += len(kill)
    if keep_connected:
        info["guard"] = guard
    info["s"] = round(clock() - t0, 1)
    return info
