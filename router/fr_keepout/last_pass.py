"""E190: a last pass after every stage that deletes copper. Each open connection is laid alone with gridroute's fallback
search on the current copper, then refill + DRC; kept only if shorts and errors do not rise and unconnected falls.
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
    bt = {t: (v.get("error", 0) + v.get("errors", 0)) for t, v in (r.get("by_type") or {}).items() if isinstance(v, dict)}
    return reroute.gate_score(r, r["unconnected"]), r["report"], bt


def last_pass(out, input_board, deadline: float, extra_args=None) -> dict:
    t0 = time.monotonic()
    out, inp = Path(out).resolve(), Path(input_board).resolve()
    work = out.parent
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    extra = fallback.grid_extra_args() if extra_args is None else extra_args
    cand = work / (out.stem + "-last.kicad_pcb")
    if out.with_suffix(".kicad_pro").exists():
        cand.with_suffix(".kicad_pro").write_bytes(out.with_suffix(".kicad_pro").read_bytes())
    best, report, best_bt = _score(out, inp)
    rejects: list = []
    no_path_set: set = set()
    info = {"before": best, "tried": 0, "kept": 0, "sweeps": 0, "gate_rejected": 0, "no_path": 0}
    est = max(8.0, time.monotonic() - t0)
    tried: set = set()
    while info["sweeps"] < MAX_SWEEPS:
        todo = [c for c in fallback.connections_pos(report) if (c[1], c[2]) not in tried and (c[1], c[2]) not in no_path_set]
        todo.sort(key=lambda c: abs(c[3][0] - c[4][0]) + abs(c[3][1] - c[4][1]))
        todo = [c[:3] for c in todo]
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
                no_path_set.add((ua, ub))
                continue
            t1 = time.monotonic()
            kicad_py.run("refill", cand, cand)
            sc, rep, bt = _score(cand, inp)
            est = max(est * 0.5, time.monotonic() - t1)
            if sc[0] <= best[0] and sc[2] <= best[2] and sc[1] < best[1]:   # strict: shorts, errors never rise
                cand.replace(out)
                best, report, best_bt = sc, rep, bt
                info["kept"] += 1
                kept_sweep += 1
            else:
                info["gate_rejected"] += 1
                rejects.append({"net": net, "score": list(sc), "added": {t: n - best_bt.get(t, 0) for t, n in bt.items() if n > best_bt.get(t, 0)}})
        if not kept_sweep or info.get("stopped"):
            break
        tried = set()   # kept paths change the board: connections get another try in the next sweep
    for q in (cand, cand.with_suffix(".kicad_pro"), cand.with_suffix(".kicad_prl")):
        q.unlink(missing_ok=True)
    info["rejects"] = rejects
    info["after"] = best
    info["s"] = round(time.monotonic() - t0, 1)
    return info
