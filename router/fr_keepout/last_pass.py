"""E190: a last pass after every stage that deletes copper. Each open connection is laid alone with gridroute's fallback
search on the current copper, then refill + DRC; kept only if the gate score (shorts, unconnected, errors) improves.
Sweeps repeat until one adds nothing or the deadline (time.monotonic()) passes. Nothing runs after it."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from eval import drc, kicad_py, metrics
from router.fr_keepout import fallback, keepout, reroute

PER_CONN_S = 40.0
MAX_SWEEPS = 4


def _score(p: Path, inp: Path):
    r = drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    return reroute.gate_score(r, r["unconnected"]), r["report"]


def last_pass(out, input_board, deadline: float, extra_args=None) -> dict:
    t0 = time.monotonic()
    out, inp = Path(out).resolve(), Path(input_board).resolve()
    work = out.parent
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    extra = fallback.grid_extra_args() if extra_args is None else extra_args
    cand = work / (out.stem + "-last.kicad_pcb")
    if out.with_suffix(".kicad_pro").exists():
        cand.with_suffix(".kicad_pro").write_bytes(out.with_suffix(".kicad_pro").read_bytes())
    best, report = _score(out, inp)
    info = {"before": best, "tried": 0, "kept": 0, "sweeps": 0, "gate_rejected": 0, "no_path": 0}
    est = max(8.0, time.monotonic() - t0)
    tried: set = set()
    while info["sweeps"] < MAX_SWEEPS:
        todo = [c for c in fallback.connections(report) if (c[1], c[2]) not in tried]
        if not todo or time.monotonic() > deadline - est:
            break
        info["sweeps"] += 1
        kept_sweep = 0
        for net, ua, ub in todo:
            left = deadline - time.monotonic()
            if left < est + 6:
                info["stopped"] = "time"
                break
            tried.add((ua, ub))
            info["tried"] += 1
            try:
                p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(out), str(cand), net, ua, ub,
                                    str(minima["min_track_width"]), str(minima["min_clearance"]),
                                    str(minima.get("min_copper_edge_clearance", 0.3)), str(min(PER_CONN_S, left - est - 2))] + extra,
                                   capture_output=True, text=True, timeout=PER_CONN_S + 30)
                res = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
            except Exception as e:  # noqa: BLE001
                res = {"ok": False, "error": str(e)[:60]}
            if not res.get("ok"):
                info["no_path"] += 1
                continue
            t1 = time.monotonic()
            kicad_py.run("refill", cand, cand)
            sc, rep = _score(cand, inp)
            est = max(est * 0.5, time.monotonic() - t1)
            if sc < best:
                cand.replace(out)
                best, report = sc, rep
                info["kept"] += 1
                kept_sweep += 1
            else:
                info["gate_rejected"] += 1
        if not kept_sweep or info.get("stopped"):
            break
        tried = set()   # kept paths change the board: connections get another try in the next sweep
    for q in (cand, cand.with_suffix(".kicad_pro"), cand.with_suffix(".kicad_prl")):
        q.unlink(missing_ok=True)
    info["after"] = best
    info["s"] = round(time.monotonic() - t0, 1)
    return info
