"""v17 (pcb-bi3) / v18 (pcb-m2s): connect pairs still unconnected after reroute with a grid A* (gridroute.py, run under
KiCad's python).

Freerouting leaves a connection unrouted when it is stuck on its own heuristics (synth-L2-1 N4: a free corner pad it
never reaches, even with every other net protected, removed or ripped up). A grid A* with the board's other-net copper
as obstacles finds the path.
v18: pairs are routed in batches (each A* call reads the previous call's board, ~3 s), then one refill + one DRC
scores the batch; it is kept if (shorts, unconnected, errors) improves, else bisected and the good half kept. On
bms-c1 a refill + DRC per pair left time for 2 pairs of 57.
"""
from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

from eval import drc, geom, kicad_py, metrics, sexpr
from router.fr_keepout import keepout, reroute

GRIDROUTE = Path(__file__).with_name("gridroute.py")
MIN_S = 8.0         # skip when less than this remains (a batch needs one A* ~3 s + refill/DRC ~5 s)
PER_CONN_S = 40.0   # A* cap per connection
MAX_TRIES = 60      # connections attempted per board
BATCH = 8           # connections per refill + DRC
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


def accept_batch(batch: list, evaluate, commit, best: tuple) -> tuple[tuple, list]:
    """Keep the good part of `batch`. evaluate(sub) builds a candidate with those pairs and returns its score (None if
    nothing was routed); commit() makes the last candidate the board. A batch that does not improve `best` is
    bisected; a single pair that does not improve is dropped. Returns (best, accepted pairs)."""
    if not batch:
        return best, []
    sc = evaluate(batch)
    if sc is not None and sc < best:
        commit()
        return sc, list(batch)
    if len(batch) == 1:
        return best, []
    mid = len(batch) // 2
    best, a = accept_batch(batch[:mid], evaluate, commit, best)
    best, b = accept_batch(batch[mid:], evaluate, commit, best)
    return best, a + b


def _fp(c) -> tuple:
    """Geometry fingerprint of a copper item (kind, layer, points, width): stable across a KiCad save."""
    lay = geom.layers_of(c)[0] if sexpr.head(c) != "via" else "via"
    pts = sorted((round(x, 3), round(y, 3)) for x, y in geom.copper_points(c))
    w = sexpr.find(c, "width") or sexpr.find(c, "size")
    return (sexpr.head(c), lay, tuple(pts), round(float(w[1]), 3) if w is not None and len(w) > 1 else None)


def copper_fps(board) -> set:
    return {_fp(c) for c in geom.copper(sexpr.parse_file(board))}


def drop_named_own(board, before: set, run_drc, deadline: float, clock=time.monotonic, est_s: float = 10.0) -> dict:
    """v21 (pcb-3yu): the evaluator deletes every copper item a DRC error names and repeats (a dangling stub names its
    neighbour, one item per round; NRC2016_usb_sio needed 69 rounds against a cap of 30). Delete here the fallback's
    own copper (fingerprint not in `before`) that an error names, DRC again, until none is named. Its legal
    connections stay. When the deadline comes first, delete all its copper on the nets still named.
    run_drc(path) -> KiCad report dict. Edits `board` in place; returns info."""
    board = Path(board)
    tree = sexpr.parse_file(board)
    metrics._normalize_uuids(tree)
    info = {"rounds": 0, "deleted": 0, "own": 0, "by_deadline": False}
    own = {geom.uuid_of(c) for c in geom.copper(tree) if _fp(c) not in before}
    info["own"] = len(own)
    if not own:
        return info
    nets = metrics.item_nets(tree)
    metrics._write(tree, board)
    while True:
        named = metrics._bad_uuids(run_drc(board)) & own
        if not named:
            break
        if clock() + est_s > deadline:
            bad_nets = {nets.get(u, "") for u in named}
            named = {u for u in own if nets.get(u, "") in bad_nets}
            info["by_deadline"] = True
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in named)]
        own -= named
        info["deleted"] += len(named)
        info["rounds"] += 1
        metrics._write(tree, board)
        if info["by_deadline"]:
            break
    return info


def fallback(out, input_board, deadline: float) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns info."""
    t_start = time.monotonic()
    out, input_board = Path(out).resolve(), Path(input_board).resolve()
    work = out.parent
    info: dict = {"tried": 0, "added": 0, "batches": [], "routed_fail": 0}
    minima = keepout.board_minima(input_board.with_suffix(".kicad_pro"))
    before_fps = copper_fps(out)
    r = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    best = reroute.gate_score(r, r["unconnected"])
    info["before"] = best
    info["drc0_s"] = round(time.monotonic() - t_start, 1)
    todo = connections(r["report"])
    info["unconnected"] = len(todo)
    seen: set = set()
    cand = work / (out.stem + "-gridfb.kicad_pcb")
    tmp = work / (out.stem + "-gridfb-step.kicad_pcb")
    for p in (cand, tmp):
        if out.with_suffix(".kicad_pro").exists():
            p.with_suffix(".kicad_pro").write_bytes(out.with_suffix(".kicad_pro").read_bytes())
    eval_s = [max(10.0, 1.3 * info["drc0_s"] + 4)]   # refill + DRC estimate, updated from the first evaluation
    state: dict = {"stop": False}

    def route_pair(src: Path, dst: Path, net, ua, ub, cap) -> dict:
        try:
            p = subprocess.run(["/usr/bin/python3", str(GRIDROUTE), str(src), str(dst), net, ua, ub,
                                str(minima["min_track_width"]), str(minima["min_clearance"]),
                                str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)],
                               capture_output=True, text=True, timeout=cap + 15)
            return json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception as e:  # noqa: BLE001 - optional pass
            return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:100]}"}

    def evaluate(sub: list) -> tuple | None:
        """Chain the A* over `sub` starting from `out` into cand; refill; score."""
        src, routed = out, 0
        for net, ua, ub in sub:
            left = deadline - time.monotonic() - eval_s[0]
            if left < 4:
                state["stop"] = True
                break
            dst = tmp if src is not tmp else cand
            res = route_pair(src, dst, net, ua, ub, min(PER_CONN_S, left - 1))
            if res.get("ok"):
                src, routed = dst, routed + 1
            else:
                info["routed_fail"] += 1
        if not routed:
            return None
        if src is not cand:
            cand.write_bytes(src.read_bytes())
        t1 = time.monotonic()
        kicad_py.run("refill", cand, cand)
        r2 = drc.run(cand, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        sc = reroute.gate_score(r2, r2["unconnected"] if r2["unconnected"] < metrics.UNCONNECTED_CAP
                                else reroute._score(cand, input_board, work)[1])
        eval_s[0] = max(eval_s[0] * 0.5, time.monotonic() - t1)
        state["report"] = r2["report"]
        return sc

    def commit():
        cand.replace(out)

    while todo and info["tried"] < MAX_TRIES and not state["stop"]:
        if deadline - time.monotonic() < MIN_S:
            info["stopped"] = "time"
            break
        batch = []
        for t in todo:
            if (t[1], t[2]) not in seen and len(batch) < BATCH:
                batch.append(t)
        if not batch:
            break
        seen.update((t[1], t[2]) for t in batch)
        info["tried"] += len(batch)
        t1 = time.monotonic()
        best, acc = accept_batch(batch, evaluate, commit, best)
        info["batches"].append({"n": len(batch), "accepted": len(acc), "score": best,
                                "s": round(time.monotonic() - t1, 1), "nets": sorted({b[0] for b in batch})[:6]})
        if acc:
            info["added"] += len(acc)
            todo = [t for t in connections(state["report"]) if (t[1], t[2]) not in seen]
        else:
            todo = [t for t in todo if (t[1], t[2]) not in seen]
    if state["stop"]:
        info["stopped"] = "time"
    for p in (cand, tmp):
        p.unlink(missing_ok=True)
        p.with_suffix(".kicad_pro").unlink(missing_ok=True)
        p.with_suffix(".kicad_prl").unlink(missing_ok=True)
    info["after"] = best
    if info["added"]:
        def run_drc(path):
            return drc.run(path, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)["report"]
        info["cleanup"] = drop_named_own(out, before_fps, run_drc, deadline, est_s=eval_s[0])
        if info["cleanup"]["deleted"]:
            r3 = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
            info["after"] = reroute.gate_score(r3, r3["unconnected"])
    return info
