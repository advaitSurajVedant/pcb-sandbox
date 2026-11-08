"""pcb-s3wl (v38): opt-in power pour (`--power-pour`).

After the routing passes, for each net that still has an open connection (so it is a net of the input board with pads
on 2+ copper islands), add one zone of that net on one copper layer, inside Edge.Cuts and outside the keep-outs on
that layer, filled by pcbnew. Keep it only if it closes >= 1 open and adds no DRC error and no short; else drop it.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

from eval import drc, kicad_py, metrics
from router.fr_keepout import fallback

HELPER = Path(__file__).with_name("pour_pcbnew.py")

def _window() -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW


def _stalled(t_gain, clock=time.monotonic) -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW and clock() - t_gain > shares.WINDOW_S


RESERVE_S = 30.0     # `route` keeps this much of the budget for the pass when it is on
MIN_S = 20.0         # a trial = save + refill + DRC
ENABLED = False      # `--power-pour`


TIMES: dict = {}


def _t(key, t0):
    d = TIMES.setdefault(key, [0, 0.0])
    d[0] += 1
    d[1] = round(d[1] + time.monotonic() - t0, 2)


def _pcbnew(args: list[str]) -> dict:
    t0 = time.monotonic()
    try:
        return _pcbnew_run(args)
    finally:
        _t("pcbnew_" + args[0], t0)


def _pcbnew_run(args: list[str]) -> dict:
    p = subprocess.run(["/usr/bin/python3", str(HELPER)] + args, capture_output=True, text=True, timeout=300)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout)[-200:])
    return json.loads(p.stdout.strip().splitlines()[-1])


def _score(path: Path, rules_from: Path) -> tuple[list[str], int, int]:
    t0 = time.monotonic()
    r = drc.run(path, rules_from=rules_from, severity_overrides=metrics.POLICY, return_report=True)
    _t("drc", t0)
    return [c[0] for c in fallback.connections_pos(r["report"])], r["errors"], r["shorts"]


def open_nets(opens: list[str]) -> list[str]:
    seen: list[str] = []
    for n in opens:
        if n and n not in seen:
            seen.append(n)
    return seen


def accept(before: tuple, after: tuple) -> bool:
    """before/after = (opens, errors, shorts): closes >= 1 open, adds no error and no short."""
    return len(after[0]) < len(before[0]) and after[1] <= before[1] and after[2] <= before[2]


GUARD_PATH = ("free", "via")


def guard_on() -> bool:
    return os.environ.get("PCB_POUR_GUARD") == "1"


def _paths(board: Path, input_board: Path) -> dict:
    """E429: {(net, a, b): class} for the open connections of `board` (autopsy with KiCad connectivity)."""
    import importlib.util
    import sys
    A = sys.modules.get("autopsy")
    if A is None:
        sp = importlib.util.spec_from_file_location("autopsy", Path(__file__).resolve().parents[2] / "tools/autopsy.py")
        A = importlib.util.module_from_spec(sp)
        sys.modules["autopsy"] = A
        sp.loader.exec_module(A)
    r = A.autopsy(str(board), str(input_board), None, crossings_budget=0, kicad=True)
    return {(o["net"], tuple(o["a"]), tuple(o["b"])): o["class"] for o in r["list"]}


def lost_paths(before: dict, after: dict) -> list:
    """Open ends that had a grid path (free/via) before and are still open, but walled in, after."""
    return [k for k, c in before.items() if c in GUARD_PATH and k in after and after[k] not in GUARD_PATH]


def guard_ok(state: dict, cand: Path, input_board: Path, label: str, info: dict) -> bool:
    """E429 (PCB_POUR_GUARD=1): refuse a pour after which an open end of another net loses its grid path.
    state['paths'] caches the autopsy of the current board (set by the caller on a kept pour)."""
    if not guard_on():
        return True
    try:
        after = _paths(cand, input_board)
        lost = lost_paths(state["paths"], after)
    except Exception as e:
        info.setdefault("errors", []).append(f"guard {label}: {str(e)[:80]}")
        return True
    if lost:
        info.setdefault("refused", []).append(f"{label}: {len(lost)} ends walled in")
        return False
    state["paths_new"] = after
    return True


BATCH = 10 # E222: pours tried per refill + DRC; E222_ON=1 -> batched refill (default: one refill + DRC per pour)


def power_pour(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    if os.environ.get("E222_ON") == "1":
        return power_pour_batched(out, input_board, deadline, clock)
    return power_pour_single(out, input_board, deadline, clock)


def power_pour_batched(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    """E222: same accept rule per pour, but a batch of net/layer pours is added, refilled and scored once. A batch that
    is not accepted is dropped whole (the usual case); one that is accepted, or fails on an error, is split in halves
    until single pours decide. A net's next layer is tried in a later round, only if no layer has been kept for it."""
    out, input_board = Path(out), Path(input_board)
    cur = _score(out, input_board)
    info: dict = {"before": len(cur[0]), "kept": [], "tried": 0, "nets": [], "batched": True}
    cand = out.with_name(out.stem + "-pour.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        if input_board.with_suffix(ext).exists():
            shutil.copyfile(input_board.with_suffix(ext), cand.with_suffix(ext))
    pro = input_board.with_suffix(".kicad_pro")
    pairs_f = out.with_name(out.stem + "-pairs.json")
    orders: dict[str, list[str]] = {}
    t_gain = clock()
    for net in open_nets(cur[0]):
        info["nets"].append(net)
        try:
            orders[net] = _pcbnew(["layers", str(out), net])["order"]
        except Exception as e:
            info.setdefault("errors", []).append(f"{net}: {str(e)[:80]}")
    state = {"cur": cur, "t_gain": t_gain, "stop": False}
    if guard_on():
        try:
            state["paths"] = _paths(out, input_board)
        except Exception as e:
            info.setdefault("errors", []).append(f"guard base: {str(e)[:80]}")
            os.environ["PCB_POUR_GUARD"] = "0"

    def trial(items):
        """items: [(net, layer)]. True when the batch is accepted as a whole (cand holds it)."""
        if clock() + MIN_S > deadline:
            info["timeout"] = True
            state["stop"] = True
            return False
        if _stalled(state["t_gain"], clock):
            info["stopped"] = "no progress (window)"
            state["stop"] = True
            return False
        info["tried"] += len(items)
        state["gain"] = False
        try:
            pairs_f.write_text(json.dumps(items))
            _pcbnew(["zones", str(out), str(cand), str(pro), str(pairs_f)])
            t0 = time.monotonic()
            kicad_py.run("refill", cand, cand)
            _t("refill", t0)
            new = _score(cand, input_board)
            state["gain"] = len(new[0]) < len(state["cur"][0])
        except Exception as e:
            info.setdefault("errors", []).append(f"{len(items)} pours: {str(e)[:80]}")
            return False
        if accept(state["cur"], new) and guard_ok(state, cand, input_board, "+".join(f"{n}@{l}" for n, l in items), info):
            state["new"] = new
            return True
        return False

    def decide(items):
        """Keep the pours of `items` that pass one at a time (in order); returns the kept (net, layer) list."""
        if state["stop"] or not items:
            return []
        ok = trial(items)
        if not ok:
            if len(items) == 1 or state["stop"]:
                return []
            # an error in a batch may come from one pour only: split; a batch with no gain at all is dropped whole
            if not state.get("gain"):
                return []
            h = len(items) // 2
            return decide(items[:h]) + decide(items[h:])
        if len(items) == 1:
            cand.replace(out)
            state["cur"] = state["new"]
            if guard_on():
                state["paths"] = state["paths_new"]
            state["t_gain"] = clock()
            info["kept"].append(f"{items[0][0]}@{items[0][1]}")
            return list(items)
        h = len(items) // 2
        return decide(items[:h]) + decide(items[h:])

    pending = list(orders)
    depth = 0
    while pending and not state["stop"]:
        batch_all = [(n, orders[n][depth]) for n in pending if depth < len(orders[n])]
        if not batch_all:
            break
        done_nets = set()
        for i in range(0, len(batch_all), BATCH):
            for n, _lay in decide(batch_all[i:i + BATCH]):
                done_nets.add(n)
            if state["stop"]:
                break
        pending = [n for n in pending if n not in done_nets and depth + 1 < len(orders[n])]
        depth += 1
    cand.unlink(missing_ok=True)
    pairs_f.unlink(missing_ok=True)
    info["after"] = len(state["cur"][0])
    return info


def power_pour_single(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    """Edit `out` in place. `deadline` is a clock() limit. Returns {before, after, kept, tried, nets}."""
    out, input_board = Path(out), Path(input_board)
    cur = _score(out, input_board)
    info: dict = {"before": len(cur[0]), "kept": [], "tried": 0, "nets": []}
    cand = out.with_name(out.stem + "-pour.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        if input_board.with_suffix(ext).exists():
            shutil.copyfile(input_board.with_suffix(ext), cand.with_suffix(ext))
    pro = input_board.with_suffix(".kicad_pro")
    t_gain = clock()
    gst: dict = {}
    if guard_on():
        try:
            gst["paths"] = _paths(out, input_board)
        except Exception as e:
            info.setdefault("errors", []).append(f"guard base: {str(e)[:80]}")
            os.environ["PCB_POUR_GUARD"] = "0"
    for net in open_nets(cur[0]):
        if _stalled(t_gain, clock):
            info["stopped"] = "no progress (window)"
            break
        info["nets"].append(net)
        try:
            order = _pcbnew(["layers", str(out), net])["order"]
        except Exception as e:
            info.setdefault("errors", []).append(f"{net}: {str(e)[:80]}")
            continue
        for lay in order:
            if clock() + MIN_S > deadline:
                info["timeout"] = True
                break
            info["tried"] += 1
            try:
                _pcbnew(["zone", str(out), str(cand), net, lay, str(pro)])
                t0 = time.monotonic()
                kicad_py.run("refill", cand, cand)
                _t("refill", t0)
                new = _score(cand, input_board)
            except Exception as e:
                info.setdefault("errors", []).append(f"{net}/{lay}: {str(e)[:80]}")
                continue
            if accept(cur, new) and guard_ok(gst, cand, input_board, f"{net}@{lay}", info):
                cand.replace(out)
                cur = new
                if guard_on():
                    gst["paths"] = gst["paths_new"]
                info["kept"].append(f"{net}@{lay}")
                t_gain = clock()
                break
        if info.get("timeout"):
            break
    cand.unlink(missing_ok=True)
    info["after"] = len(cur[0])
    return info
