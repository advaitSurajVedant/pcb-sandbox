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
EXEMPT_SEGS: set = set()  # E487: legalize.seg_key of locked bus segments: never deleted as dangling
EXEMPT_VIAS: set = set()  # E487: legalize.via_key of locked bus vias
EST_S = 15.0  # a DRC round on a large board


def clean(out, rules_input, input_board, deadline: float, clock=time.monotonic, keep_connected: bool = False,
          run_drc=None, lane_keys=None) -> dict:
    """Edits `out` in place. rules_input: the board whose project files carry the rules; input_board: the starter."""
    out = Path(out)
    t0 = clock()
    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0, "lane_cut": 0}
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
        named, pos = set(), {}
        for v in rep["report"].get("violations") or []:
            if v.get("type") in TYPES and not drc._is_excluded(v):
                named |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
                for it in v.get("items") or []:
                    if it.get("uuid") and it.get("pos"):
                        pos[it["uuid"]] = (float(it["pos"]["x"]), float(it["pos"]["y"]))
        kill = named - in_uuids - protected
        if EXEMPT_SEGS or EXEMPT_VIAS:  # E487: the locked bus copper stays, whatever its loose ends
            from router.fr_keepout import legalize as _lg
            kill -= {u for c in geom.copper(sexpr.parse_file(out)) if (u := geom.uuid_of(c)) in kill
                     and (_lg.seg_key(c) in EXEMPT_SEGS or _lg.via_key(c) in EXEMPT_VIAS)}
        cuts = {}
        if lane_keys:  # E293: a lane segment is cut back to its last joint, never deleted past a joint
            cuts = _lane_cuts(out, kill, pos, lane_keys, info)
            kill -= set(cuts)
        info["left"] = len(named - kill)
        if not kill and not cuts:
            break
        if keep_connected:
            backup = out.read_bytes()
            last_round = set(kill) | set(cuts)
        tree = sexpr.parse_file(out)
        for c in tree:
            u = geom.uuid_of(c) if sexpr.head(c) in geom.COPPER_KINDS else None
            if u in cuts:
                n = sexpr.find(c, cuts[u][0])
                n[1], n[2] = repr(cuts[u][1][0]), repr(cuts[u][1][1])
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in kill)]
        metrics._write(tree, out)
        info["deleted"] += len(kill) + len(cuts)
    if keep_connected:
        info["guard"] = guard
    info["s"] = round(clock() - t0, 1)
    return info


def _lane_cuts(out, kill, pos, lane_keys, info) -> dict:
    """{uuid: (end name, new point)} for the named lane segments that have a joint on their body. Lane segments
    with no joint stay in `kill` (nothing past a joint is lost); the open-count guard still covers them."""
    from router.fr_keepout import legalize, trim
    tree = sexpr.parse_file(out)
    nm, pads = geom.netmap(tree), geom.pads(tree)
    cuts = {}
    for c in geom.copper(tree):
        u = geom.uuid_of(c)
        if u in kill and u in pos and legalize.seg_key(c) in lane_keys:
            r = trim.plan(tree, c, pos[u], nm, pads)
            if r:
                cuts[u] = r
    info["lane_cut"] += len(cuts)
    return cuts
