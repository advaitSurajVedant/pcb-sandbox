"""Dangling-overhang trimmer (pcb-fvf0, opt-in `--dangling-trim-overhang`; off = v44 output unchanged).

After the dangling clean-up (and its guard), a routed straight track that KiCad still calls track_dangling and that
has a same-net contact in its interior (a pad, a via, or the end of another same-net track on its layer) is shortened:
its free end moves to the contact nearest the free end. No dangling end is then left for the scorer to delete, so the
connection the long segment carried survives. A trim is kept only if the open count and the violation count do not
rise (else the file is restored). Stubs with no interior contact are left to the existing clean-up.
"""
from __future__ import annotations

import math
import time
from pathlib import Path

from eval import drc, geom, metrics, sexpr

MAX_ROUNDS = 3
EST_S = 15.0
EPS = 0.02  # a contact closer than this to either end is an end contact, not an interior one
TOL = 0.05  # a contact this close to the segment's line counts as touching it


def _along(a, b, p):
    length = math.dist(a, b)
    t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (length * length)
    t = max(0.0, min(1.0, t))
    q = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    return t * length, math.dist(p, q)


def plan(tree, seg, free_pos, nm=None, pads=None):
    """(which end, new (x, y)) for the free end of `seg`, or None. free_pos: the dangling end (any point near it)."""
    if sexpr.head(seg) != "segment":
        return None
    nm = nm if nm is not None else geom.netmap(tree)
    p1, p2 = geom.xy(seg, "start"), geom.xy(seg, "end")
    if p1 is None or p2 is None or math.dist(p1, p2) < 2 * EPS:
        return None
    if math.dist(free_pos, p1) <= math.dist(free_pos, p2):
        a, b, which = p1, p2, "start"
    else:
        a, b, which = p2, p1, "end"
    length, net, lay = math.dist(a, b), geom.net_of(seg, nm), set(geom.layers_of(seg))
    cands = []  # (s from the free end, point)

    def consider(q):
        s, dist = _along(a, b, q)
        if dist <= TOL and EPS < s < length - EPS:
            cands.append((s, q))

    for p in (pads if pads is not None else geom.pads(tree, nm)):
        if p.net == net and (lay & set(p.layers) or "*.Cu" in p.layers):
            consider((p.x, p.y))
    for c in geom.copper(tree):
        if c is seg or geom.net_of(c, nm) != net:
            continue
        if sexpr.head(c) == "via":
            if lay & set(geom.via_span(c) or []):
                consider(geom.xy(c, "at"))
        elif sexpr.head(c) in ("segment", "arc") and lay & set(geom.layers_of(c)):
            for q in geom.end_points(c):
                consider(q)
    if not cands:
        return None
    return which, min(cands)[1]


def trim_overhang(out, rules_input, input_board, deadline: float, clock=time.monotonic, run_drc=None) -> dict:
    out = Path(out)
    t0 = clock()
    info = {"found": 0, "trimmed": 0, "rounds": 0, "opens_before": None, "opens_after": None, "s": 0.0}
    run_drc = run_drc or (lambda: drc.run(out, rules_from=rules_input, severity_overrides=metrics.POLICY,
                                          return_report=True))
    in_uuids = {u for c in geom.copper(sexpr.parse_file(input_board)) if (u := geom.uuid_of(c))}
    est, refused, rep = EST_S, set(), None
    while info["rounds"] < MAX_ROUNDS:
        if clock() + 2 * est > deadline:
            break
        t1 = clock()
        rep = rep or run_drc()
        est = max(5.0, 1.5 * (clock() - t1))
        info["rounds"] += 1
        opens0 = rep.get("unconnected")
        nviol0 = len(rep["report"].get("violations") or [])
        if info["opens_before"] is None:
            info["opens_before"] = opens0
        info["opens_after"] = opens0
        items = {}
        for v in rep["report"].get("violations") or []:
            if v.get("type") == "track_dangling" and not drc._is_excluded(v):
                for it in v.get("items") or []:
                    u, pos = it.get("uuid"), it.get("pos")
                    if u and pos and u not in in_uuids and u not in refused:
                        items[u] = (float(pos["x"]), float(pos["y"]))
        tree = sexpr.parse_file(out)
        nm, pads = geom.netmap(tree), geom.pads(tree)
        todo = []
        for c in geom.copper(tree):
            u = geom.uuid_of(c)
            r = plan(tree, c, items[u], nm, pads) if u in items else None
            if r:
                todo.append((c, u, r))
        if not todo:
            break
        info["found"] += len(todo)
        backup = out.read_bytes()
        for c, _u, (which, q) in todo:
            n = sexpr.find(c, which)
            n[1], n[2] = repr(q[0]), repr(q[1])
        metrics._write(tree, out)
        rep = run_drc()
        worse = (rep.get("unconnected") is not None and opens0 is not None and rep["unconnected"] > opens0) \
            or len(rep["report"].get("violations") or []) > nviol0
        if worse:  # a trim that opens a net or adds a violation is undone for good
            out.write_bytes(backup)
            refused |= {u for _c, u, _r in todo}
            rep = None
            continue
        info["trimmed"] += len(todo)
        info["opens_after"] = rep.get("unconnected")
    info["s"] = round(clock() - t0, 1)
    return info
