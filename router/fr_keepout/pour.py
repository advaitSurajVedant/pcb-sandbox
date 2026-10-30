"""pcb-s3wl (v38): opt-in power pour (`--power-pour`).

After the routing passes, for each net that still has an open connection (so it is a net of the input board with pads
on 2+ copper islands), add one zone of that net on one copper layer, inside Edge.Cuts and outside the keep-outs on
that layer, filled by pcbnew. Keep it only if it closes >= 1 open and adds no DRC error and no short; else drop it.
"""
from __future__ import annotations

import json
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


def power_pour(out, input_board, deadline: float, clock=time.monotonic) -> dict:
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
            if accept(cur, new):
                cand.replace(out)
                cur = new
                info["kept"].append(f"{net}@{lay}")
                t_gain = clock()
                break
        if info.get("timeout"):
            break
    cand.unlink(missing_ok=True)
    info["after"] = len(cur[0])
    return info
