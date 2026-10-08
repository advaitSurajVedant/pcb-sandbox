"""v17 (pcb-bi3): connect pairs still unconnected after reroute with a grid A* (gridroute.py, run under KiCad's python).

Freerouting leaves a connection unrouted when it is stuck on its own heuristics (synth-L2-1 N4: a free corner pad it
never reaches, even with every other net protected, removed or ripped up). A grid A* with the board's other-net copper
as obstacles finds the path. Each result is refilled and kept only if (shorts, unconnected, errors) improves.
"""
from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

from eval import drc, kicad_py, metrics
from router.fr_keepout import keepout, reroute

GRIDROUTE = Path(__file__).with_name("gridroute.py")
MIN_S = 15.0        # skip when less than this remains
PER_CONN_S = 40.0   # A* cap per connection
MAX_TRIES = 12      # connections attempted per board
_BRACKET = re.compile(r"\[([^\]]*)\]")


def connections(report: dict) -> list[tuple[str, str, str]]:
    """(net, uuidA, uuidB) for each unconnected_items violation whose two items share a net name."""
    out = []
    for v in report.get("unconnected_items") or []:
        its = v.get("items") or []
        if len(its) != 2 or not all(i.get("uuid") for i in its):
            continue
        nets = [m.group(1) for m in (_BRACKET.search(i.get("description") or "") for i in its) if m]
        if nets and nets[0]:
            out.append((nets[0], its[0]["uuid"], its[1]["uuid"]))
    return out


def fallback(out, input_board, deadline: float) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns info."""
    out, input_board = Path(out).resolve(), Path(input_board).resolve()
    work = out.parent
    info: dict = {"tried": 0, "added": 0, "conns": []}
    minima = keepout.board_minima(input_board.with_suffix(".kicad_pro"))
    r = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    best = reroute.gate_score(r, r["unconnected"])
    info["before"] = best
    todo = connections(r["report"])
    info["unconnected"] = len(todo)
    seen: set = set()
    cand = work / (out.stem + "-gridfb.kicad_pcb")
    if out.with_suffix(".kicad_pro").exists():
        cand.with_suffix(".kicad_pro").write_bytes(out.with_suffix(".kicad_pro").read_bytes())
    while todo and info["tried"] < MAX_TRIES:
        net, ua, ub = todo.pop(0)
        left = deadline - time.monotonic()
        if left < MIN_S:
            info["stopped"] = "time"
            break
        if (ua, ub) in seen:
            continue
        seen.add((ua, ub))
        rec: dict = {"net": net}
        info["conns"].append(rec)
        info["tried"] += 1
        cap = min(PER_CONN_S, left - 3)
        try:
            p = subprocess.run(["/usr/bin/python3", str(GRIDROUTE), str(out), str(cand), net, ua, ub,
                                str(minima["min_track_width"]), str(minima["min_clearance"]),
                                str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)],
                               capture_output=True, text=True, timeout=cap + 15)
            res = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception as e:  # noqa: BLE001 - optional pass
            rec["error"] = f"{type(e).__name__}: {str(e)[:100]}"
            continue
        rec.update({k: res[k] for k in ("ok", "segments", "vias", "error", "s") if k in res})
        if not res.get("ok"):
            continue
        kicad_py.run("refill", cand, cand)
        r2 = drc.run(cand, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        sc = reroute.gate_score(r2, r2["unconnected"] if r2["unconnected"] < metrics.UNCONNECTED_CAP
                                else reroute._score(cand, input_board, work)[1])
        rec["score"] = sc
        if sc < best:
            best = sc
            cand.replace(out)
            rec["accepted"] = True
            info["added"] += 1
            r = r2  # new unconnected list may differ (item uuids unchanged for untouched items)
            todo = [t for t in connections(r["report"]) if (t[1], t[2]) not in seen]
    cand.unlink(missing_ok=True)
    cand.with_suffix(".kicad_pro").unlink(missing_ok=True)
    cand.with_suffix(".kicad_prl").unlink(missing_ok=True)
    info["after"] = best
    return info
