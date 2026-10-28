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

import random
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from eval import drc, geom, kicad_py, metrics, sexpr
from router.fr_keepout import keepout, reroute

def grid_extra_args() -> list:
    """Arguments after the 9 positional ones of gridroute.py: `grid-rules` first (v23), then `grid-net-width` (v24)."""
    return (["grid-rules"] if GRID_RULES else []) + (["grid-net-width"] if GRID_NET_WIDTH else []) + (["grid-legal"] if GRID_LEGAL else [])


GRIDROUTE = Path(__file__).with_name("gridroute.py")
GRID_NET_WIDTH = False  # v24 (pcb-rk3p): `--grid-net-width` draws each net at its own class width (extra argument)
GRID_LEGAL = False  # v30 (pcb-8ynd): `--grid-legal` mask graphics + via clearance at start cells + PCB_TARGET (extra argument)
BUNDLE_ORDER = False  # pcb-ksyd: `--bundle-order` routes the open connections bundle by bundle (predicted bundles)
GRID_FINE = False  # v36 (pcb-nbpp): a connection with "no path" is tried again at 0.05 mm pitch in a window around it
GRID_RULES = False  # v23 (pcb-mh3e): `--grid-rules` adds ARC, HOLE and MASK rules to the grid (one extra argument)

def _window() -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW


def _stalled(t_gain, clock=time.monotonic) -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW and clock() - t_gain > shares.WINDOW_S


MIN_S = 8.0         # skip when less than this remains (a batch needs one A* ~3 s + refill/DRC ~5 s)
PER_CONN_S = 40.0   # A* cap per connection
MAX_TRIES = 60      # connections attempted per board (E099 --time-shares: past it, while the last 2 batches gained)
PROGRESS_LOOP = os.environ.get("FR_FALLBACK_NOCAP") == "1"  # E187: no MAX_TRIES stop; ends when 2 batches in a row add nothing, or at the reserve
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


def connections_pos(report: dict) -> list[tuple]:
    """Like connections(), with the two item positions: (net, uuidA, uuidB, (x, y), (x, y)); positions in mm."""
    out = []
    for v in report.get("unconnected_items") or []:
        its = v.get("items") or []
        if len(its) != 2 or not all(i.get("uuid") for i in its):
            continue
        nets = [m.group(1) for m in (_BRACKET.search(i.get("description") or "") for i in its) if m]
        if nets and nets[0]:
            ps = [(float((i.get("pos") or {}).get("x", 0.0)), float((i.get("pos") or {}).get("y", 0.0))) for i in its]
            out.append((nets[0], its[0]["uuid"], its[1]["uuid"], ps[0], ps[1]))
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


CLEAN_DRCS = 3      # DRC rounds the cleanup may run; the batch loop leaves time for all of them


def own_groups(tree, own: set, nets: dict) -> dict:
    """uuid -> group id for the fallback's own copper: items of one net that share an endpoint are one connection."""
    items = {geom.uuid_of(c): c for c in geom.copper(tree) if geom.uuid_of(c) in own}
    parent = {u: u for u in items}

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    seen: dict = {}
    for u, c in items.items():
        for x, y in geom.copper_points(c):
            k = (nets.get(u, ""), round(x, 3), round(y, 3))
            if k in seen:
                parent[find(u)] = find(seen[k])
            else:
                seen[k] = u
    return {u: find(u) for u in items}


def drop_named_own(board, before: set, run_drc, deadline: float, clock=time.monotonic, est_s: float = 10.0,
                   max_drc: int = CLEAN_DRCS) -> dict:
    """v21 (pcb-3yu): the evaluator deletes every copper item a DRC error names and repeats (a dangling stub names its
    neighbour, one item per round; NRC2016_usb_sio needed 69 rounds against a cap of 30). Here the fallback's own
    copper (fingerprint not in `before`) is grouped into connections (items of a net that share an endpoint); when an
    error names any item of a group, the whole group goes at once, so a chain ends in one round. Its legal
    connections stay. At most `max_drc` DRCs run, each only if clock() + est_s <= deadline. The result is checked:
    the last DRC names none of the own copper left. When the time or the rounds run out first, ALL own copper that no
    clean DRC covered is removed (the board as at entry in the worst case) and by_deadline says so.
    run_drc(path) -> full drc.run result (a dict with "report") or a bare report. Edits `board` in place.
    Info: rounds (DRCs run), deleted, own, by_deadline, checked, s, last (the last DRC result, or None)."""
    t0 = clock()
    board = Path(board)
    tree = sexpr.parse_file(board)
    metrics._normalize_uuids(tree)
    info: dict = {"rounds": 0, "deleted": 0, "own": 0, "by_deadline": False, "capped": False,
                  "checked": True, "emptied": False, "groups": 0, "s": 0.0, "last": None}
    own = {geom.uuid_of(c) for c in geom.copper(tree) if _fp(c) not in before}
    info["own"] = len(own)
    if not own:
        return info
    nets = metrics.item_nets(tree)
    group = own_groups(tree, own, nets)
    info["groups"] = len(set(group.values()))
    metrics._write(tree, board)

    def drop(us: set):
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in us)]
        metrics._write(tree, board)
        info["deleted"] += len(us)

    while own:
        if info["rounds"] >= max_drc or clock() + est_s > deadline:
            info["by_deadline" if info["rounds"] < max_drc else "capped"] = True
            info["checked"] = False
            drop(own)           # no DRC covers what is left: hand over none of it
            own = set()
            info["emptied"] = True
            break
        t1 = clock()
        res = run_drc(board)
        est_s = max(est_s * 0.5, clock() - t1)
        info["rounds"] += 1
        info["last"] = res
        rep = res.get("report", res)
        named = metrics._bad_uuids(rep) & own
        if not named:
            break
        gone = {u for u in own if group.get(u) in {group[n] for n in named}}
        own -= gone
        drop(gone)
        if not own:             # nothing of ours left, and no DRC saw this board: it is the board as at entry
            info["emptied"] = True
            info["checked"] = False
    info["s"] = round(clock() - t0, 1)
    return info


def _keep(board: Path, dst: Path):
    """FR_KEEPOUT_KEEP evidence copy (board and .kicad_pro); never fails the run."""
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(board, dst)
        pro = board.with_suffix(".kicad_pro")
        if pro.exists():
            shutil.copyfile(pro, dst.with_suffix(".kicad_pro"))
    except OSError:
        pass


def _by_order(todo: list, net_order) -> list:
    """pcb-15lw: connections of the nets in `net_order` first, in that net order (stable); None = unchanged."""
    if not net_order:
        return todo
    rank = {n: i for i, n in enumerate(net_order)}
    return sorted(todo, key=lambda t: rank.get(t[0], len(rank)))


SHUFFLE_SEED = None  # pcb-oz62: None = unchanged order; an int shuffles the nets of the open connections with it


def fallback(out, input_board, deadline: float, net_order=None) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns info. net_order (pcb-15lw): nets routed first."""
    t_start = time.monotonic()
    out, input_board = Path(out).resolve(), Path(input_board).resolve()
    work = out.parent
    info: dict = {"tried": 0, "added": 0, "batches": [], "routed_fail": 0}
    minima = keepout.board_minima(input_board.with_suffix(".kicad_pro"))
    before_fps = copper_fps(out)
    keep = os.environ.get("FR_KEEPOUT_KEEP")
    if keep:
        _keep(out, Path(keep) / "pre_fallback.kicad_pcb")
    r = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    best = reroute.gate_score(r, r["unconnected"])
    info["before"] = best
    info["drc0_s"] = round(time.monotonic() - t_start, 1)
    todo = connections(r["report"])
    info["unconnected"] = len(todo)
    bdata = None
    if BUNDLE_ORDER and todo:
        from router.fr_keepout import bundles
        tb = time.monotonic()
        bdata = bundles.compute_sub(input_board)
        if bdata:
            ordered, n_in = bundles.order_open(connections_pos(r["report"]), bdata)
            todo = [t[:3] for t in ordered]
            info["bundle_order"] = {"bundles": len(bdata["bundles"]), "in_bundle": n_in,
                                    "s": round(time.monotonic() - tb, 1)}
        else:
            info["bundle_order"] = {"error": "no bundles"}
    if SHUFFLE_SEED is not None and todo and not net_order:  # pcb-oz62 (v43): a post-retry tries another net order
        names = sorted({t[0] for t in todo})
        random.Random(SHUFFLE_SEED).shuffle(names)
        net_order = names
        info["shuffle_seed"] = SHUFFLE_SEED
    todo = _by_order(todo, net_order)
    seen: set = set()
    cand = work / (out.stem + "-gridfb.kicad_pcb")
    tmp = work / (out.stem + "-gridfb-step.kicad_pcb")
    for p in (cand, tmp):
        if out.with_suffix(".kicad_pro").exists():
            p.with_suffix(".kicad_pro").write_bytes(out.with_suffix(".kicad_pro").read_bytes())
    eval_s = [max(10.0, 1.3 * info["drc0_s"] + 4)]   # refill + DRC estimate, updated from the first evaluation
    drc_est = max(2.0, 1.3 * info["drc0_s"] + 1.0)  # one DRC in the cleanup (no refill)
    # reserve for the cleanup: CLEAN_DRCS DRCs plus a rewrite each; the batch loop works to `end`, not `deadline`
    end = deadline - CLEAN_DRCS * (drc_est + 1.0)
    info["reserve_s"] = round(deadline - end, 1)
    state: dict = {"stop": False}

    def route_pair(src: Path, dst: Path, net, ua, ub, cap, fine=False) -> dict:
        try:
            p = subprocess.run(["/usr/bin/python3", str(GRIDROUTE), str(src), str(dst), net, ua, ub,
                                str(minima["min_track_width"]), str(minima["min_clearance"]),
                                str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)]
                               + grid_extra_args() + (["grid-fine"] if fine else []),
                               capture_output=True, text=True, timeout=cap + 15)
            res = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception as e:  # noqa: BLE001 - optional pass
            return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:100]}"}
        if not res.get("ok") and res.get("error") == "no path" and GRID_FINE and not fine:
            info["fine_tried"] = info.get("fine_tried", 0) + 1
            res = route_pair(src, dst, net, ua, ub, cap, fine=True)
            if res.get("ok"):
                info["fine_ok"] = info.get("fine_ok", 0) + 1
        return res

    def evaluate(sub: list) -> tuple | None:
        """Chain the A* over `sub` starting from `out` into cand; refill; score."""
        src, routed = out, 0
        for net, ua, ub in sub:
            left = end - time.monotonic() - eval_s[0]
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

    def _ordered(report):
        if net_order:
            return _by_order(connections(report), net_order)
        if not bdata:
            return connections(report)
        from router.fr_keepout import bundles
        return [t[:3] for t in bundles.order_open(connections_pos(report), bdata)[0]]

    gains: list = []  # accepted count of each batch so far
    t_gain = time.monotonic()
    while todo and (info["tried"] < MAX_TRIES or (PROGRESS_LOOP and any(gains[-2:]))
                    or (_window() and not _stalled(t_gain))) and not state["stop"]:
        if _stalled(t_gain):
            info["stopped"] = "no progress (window)"
            break
        if end - time.monotonic() < MIN_S:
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
        gains.append(len(acc))
        if acc:
            t_gain = time.monotonic()
        info["batches"].append({"n": len(batch), "accepted": len(acc), "score": best,
                                "s": round(time.monotonic() - t1, 1), "nets": sorted({b[0] for b in batch})[:6]})
        if acc:
            info["added"] += len(acc)
            todo = [t for t in _ordered(state["report"]) if (t[1], t[2]) not in seen]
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
        if keep:
            _keep(out, Path(keep) / "pre_cleanup.kicad_pcb")

        def run_drc(path):
            return drc.run(path, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        cl = drop_named_own(out, before_fps, run_drc, deadline, est_s=drc_est)
        last = cl.pop("last")
        info["cleanup"] = cl
        if cl["deleted"]:
            if cl["emptied"]:
                info["after"] = info["before"]      # the board as at entry
            elif cl["checked"] and last is not None:
                info["after"] = reroute.gate_score(last, last["unconnected"])   # the last DRC saw the final board
    info["end_left_s"] = round(deadline - time.monotonic(), 1)
    return info
