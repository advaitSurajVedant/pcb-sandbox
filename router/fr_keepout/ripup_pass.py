"""E192: lift-and-relay. For an open blocked by other nets' wires: lift the wires and vias of the one blocking net, lay the
open with last_pass's grid search (board's own clearance), re-lay the lifted net's connections, then refill + DRC.
Kept only if shorts and errors do not rise and unconnected falls (last_pass's gate); else the board is restored."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from eval import geom, kicad_py, metrics, sexpr
from router.fr_keepout import fallback, keepout, last_pass

PER_CONN_S = 30.0
MAX_RELAY = 8      # a lifted net that falls into more pieces than this is not tried


def _lift(src: Path, dst: Path, net: str) -> int:
    tree = sexpr.parse_file(src)
    nets = metrics.item_nets(tree)
    n = 0
    keep = []
    for c in tree:
        if sexpr.head(c) in ("segment", "arc", "via") and nets.get(geom.uuid_of(c) or "") == net:
            n += 1
            continue
        keep.append(c)
    tree[:] = keep
    metrics._write(tree, dst)
    return n


def _grid(board, out, net, ua, ub, minima, extra, cap):
    try:
        p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(board), str(out), net, ua, ub,
                            str(minima["min_track_width"]), str(minima["min_clearance"]),
                            str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)] + extra,
                           capture_output=True, text=True, timeout=cap + 30)
        return bool(json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1]).get("ok"))
    except Exception:  # noqa: BLE001
        return False


def _near(a, b, tol=0.6):
    return abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol


def _find(report, net, pa, pb):
    """The report's own pair for this net: both ends near, else one end near, else any open of the net."""
    cs = [c for c in fallback.connections_pos(report) if c[0] == net]
    for need in (2, 1, 0):
        for n, ua, ub, qa, qb in cs:
            hits = sum(_near(q, p) for q in (qa, qb) for p in (pa, pb))
            if hits >= need:
                return ua, ub
    return None


def ripup_pass(out, input_board, opens: list, deadline: float, extra_args=None) -> dict:
    """opens: [{"net","a":[x,y],"b":[x,y],"blockers":[...]}] (autopsy 'list' entries of class wires)."""
    t0 = time.monotonic()
    out, inp = Path(out).resolve(), Path(input_board).resolve()
    work = out.parent
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    extra = fallback.grid_extra_args() if extra_args is None else extra_args
    cand = work / (out.stem + "-rip.kicad_pcb")
    cand_pro = cand.with_suffix(".kicad_pro")
    if out.with_suffix(".kicad_pro").exists():
        cand_pro.write_bytes(out.with_suffix(".kicad_pro").read_bytes())
    best, _, best_bt = last_pass._score(out, inp)
    info = {"before": best, "tried": 0, "kept": 0, "rejected": 0, "relay_failed": 0, "open_failed": 0, "too_many_pieces": 0,
            "no_blocker": 0, "rejects": [], "tries": []}
    opens = sorted(opens, key=lambda o: abs(o["a"][0] - o["b"][0]) + abs(o["a"][1] - o["b"][1]))
    est = 40.0
    for o in opens:
        if deadline - time.monotonic() < est + 10:
            info["stopped"] = "time"
            break
        blk = [b for b in o.get("blockers", []) if b != o["net"] and "GND" not in b.upper()]
        if not blk:
            info["no_blocker"] += 1
            continue
        t1 = time.monotonic()
        info["tried"] += 1
        tr = {"net": o["net"], "lift": blk[0]}
        info["tries"].append(tr)
        n = _lift(out, cand, blk[0])
        tr["lifted_items"] = n
        _, rep, _ = last_pass._score(cand, inp)
        f = _find(rep, o["net"], o["a"], o["b"])
        if f is None:
            tr["result"] = "open_not_found"
            info["open_failed"] += 1
            continue
        if not _grid(cand, cand, o["net"], f[0], f[1], minima, extra, PER_CONN_S):
            tr["result"] = "open_no_path"
            info["open_failed"] += 1
            continue
        _, rep, _ = last_pass._score(cand, inp)
        todo = [c for c in fallback.connections_pos(rep) if c[0] == blk[0]]
        tr["pieces"] = len(todo)
        if len(todo) > MAX_RELAY:
            tr["result"] = "too_many_pieces"
            info["too_many_pieces"] += 1
            continue
        todo.sort(key=lambda c: abs(c[3][0] - c[4][0]) + abs(c[3][1] - c[4][1]))
        failed = 0
        for net, ua, ub, _, _ in todo:
            if not _grid(cand, cand, net, ua, ub, minima, extra, PER_CONN_S):
                failed += 1
        tr["relay_failed"] = failed
        if failed:
            info["relay_failed"] += 1
        kicad_py.run("refill", cand, cand)
        sc, rep, bt = last_pass._score(cand, inp)
        tr["score"] = list(sc)
        if sc[0] <= best[0] and sc[2] <= best[2] and sc[1] < best[1]:
            cand.replace(out)
            best, best_bt = sc, bt
            info["kept"] += 1
            tr["result"] = "kept"
        else:
            info["rejected"] += 1
            tr["result"] = "rejected"
            info["rejects"].append({"net": o["net"], "lift": blk[0], "score": list(sc), "relay_failed": failed,
                                    "added": {t: k - best_bt.get(t, 0) for t, k in bt.items() if k > best_bt.get(t, 0)}})
        tr["s"] = round(time.monotonic() - t1, 1)
        est = max(est * 0.7, time.monotonic() - t1)
        # next try starts from `out` again (restored)
    for q in (cand, cand_pro, cand.with_suffix(".kicad_prl")):
        q.unlink(missing_ok=True)
    info["after"] = best
    info["s"] = round(time.monotonic() - t0, 1)
    return info
