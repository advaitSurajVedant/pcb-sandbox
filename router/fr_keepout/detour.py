"""pcb-r0xj (v47): opt-in detour pour (`--detour-pour`).

Before routing: for the non-ground nets whose class width has no room at a pad (walled in by fine-pitch neighbours), a
path search at the board's minimum track width finds a detour to the net's next pad; those corridors are reserved with
temporary no-track/no-via rule areas so Freerouting leaves them free. After routing (and the power pour): the rule areas
go, and one trial adds a whole-board GND zone with FULL pad connection plus a net zone along each corridor whose net is
still open; kept only when it closes opens and adds no DRC error and no short (pour.accept), else the board is kept
without the zones. Nothing planned -> the route is v40's, untouched.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

from eval import kicad_py
from router.fr_keepout import pour

ENABLED = False  # `--detour-pour`
RETRY = False  # `--detour-retry` (pcb-w016, v48): the plan runs only as a retry after opens
PLAN_S = 45.0
RESERVE_S = 30.0
HELPER = Path(__file__).with_name("detour_pcbnew.py")


def _h(args: list[str], timeout: float = 300) -> dict:
    p = subprocess.run(["/usr/bin/python3", str(HELPER)] + args, capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout)[-200:])
    for ln in reversed(p.stdout.splitlines()):
        if ln.startswith("{"):
            return json.loads(ln)
    raise RuntimeError("no JSON from helper: " + p.stdout[-100:])


def make_plan(inp, work: Path) -> tuple[Path, list]:
    """(input board to route, items). Items empty -> the original input is returned."""
    inp = Path(inp)
    try:
        items = _h(["plan", str(inp), str(PLAN_S)], timeout=PLAN_S + 60)["items"]
    except Exception as e:
        print("detour_pour: plan failed: %s" % str(e)[:120], flush=True)
        return inp, []
    if not items:
        return inp, []
    work.mkdir(parents=True, exist_ok=True)
    spec = work / "spec.json"
    spec.write_text(json.dumps(items))
    inp2 = work / "input.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), inp2.with_suffix(ext))
    try:
        _h(["reserve", str(inp), str(inp2), str(spec)])
    except Exception as e:
        print("detour_pour: reserve failed: %s" % str(e)[:120], flush=True)
        return inp, []
    return inp2, items


def finish(out, rules_board, items: list, work: Path, deadline: float, clock=time.monotonic) -> dict:
    """Edit `out` in place: drop the reserve areas, then the one zone trial. `rules_board`: the original input."""
    out, rules_board = Path(out), Path(rules_board)
    info: dict = {"planned": len(items), "added": 0}
    stripped = work / "stripped.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if rules_board.with_suffix(ext).exists():
            shutil.copyfile(rules_board.with_suffix(ext), stripped.with_suffix(ext))
    _h(["strip", str(out), str(stripped)])
    stripped.replace(out)
    if clock() + pour.MIN_S > deadline:
        info["skipped"] = "time"
        return info
    cur = pour._score(out, rules_board)
    nets = pour.open_nets(cur[0])
    use = [it for it in items if it["net"] in nets]
    gnd = [n for n in nets if pour.fallback and _is_ground(n)]
    info["open_nets"] = nets
    if not use and not gnd:
        return info
    cand = work / "cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if rules_board.with_suffix(ext).exists():
            shutil.copyfile(rules_board.with_suffix(ext), cand.with_suffix(ext))
    src = out
    if gnd:
        pour._pcbnew(["zone", str(src), str(work / "gnd.kicad_pcb"), gnd[0], "F.Cu", str(rules_board.with_suffix(".kicad_pro")), "FULL"])
        src = work / "gnd.kicad_pcb"
    if use:
        spec = work / "use.json"
        spec.write_text(json.dumps(use))
        _h(["zones", str(src), str(cand), str(spec)])
    else:
        shutil.copyfile(src, cand)
    kicad_py.run("refill", cand, cand)
    new = pour._score(cand, rules_board)
    info["before"], info["after"] = len(cur[0]), len(new[0])
    if pour.accept(cur, new):
        cand.replace(out)
        info["added"] = len(use) + len(gnd)
    return info


def _is_ground(net: str) -> bool:
    import re
    return bool(re.match(r"^[/]?(.*/)?(A|D|P)?GND[A-Z0-9_]*$|^VSS[A-Z0-9_]*$", net, re.I))
