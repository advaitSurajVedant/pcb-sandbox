"""E274 (opt-in `--narrow-ribbon`, default off): before Freerouting, lay each unequal-pitch bundle as one straight ribbon at the
narrow pitch (ribbon_lay.py, /usr/bin/python3 for pcbnew), hand it to Freerouting as fixed wiring (nets stay in its network,
so it connects the pads to the ribbon and fans the last stretch), and put the copper back after the SES import."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from eval import kicad_py
from router.fr_keepout import powerfirst, staged

ENABLED = False
LANE = False  # E278 (--lane-ribbon): laned ribbons, stand-ins at both ends
LANE = False  # E278 (--lane-ribbon): laned ribbons, stand-ins at both ends
FORCED = False  # E276 (--forced-start): stand-in pad at each ribbon end replaces the narrow pad in the net
PY = "/usr/bin/python3"


def prepare(board, text: str, work: Path) -> tuple[str, dict]:
    """-> (DSN text with the ribbons as fixed wiring, info)."""
    if LANE:
        from router.fr_keepout import lane_ribbon
        return lane_ribbon.prepare(board, text, work)
    if LANE:
        from router.fr_keepout import lane_ribbon
        return lane_ribbon.prepare(board, text, work)
    rb = work / "ribbon.kicad_pcb"
    r = subprocess.run([PY, "-m", "router.fr_keepout.ribbon_lay", str(board), str(rb)] + (["forced"] if FORCED else []), capture_output=True, text=True, timeout=300)
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return text, {"applied": False, "error": (r.stderr or r.stdout)[-200:]}
    info = {k: v for k, v in res.items() if k not in ("nets", "dbg", "standins")}
    info["applied"] = res["wires"] > 0
    if not info["applied"]:
        return text, info
    (work / "ribbon_nets.json").write_text(json.dumps(res["nets"]))
    rdsn = work / "ribbon.dsn"
    kicad_py.run("export-dsn", rb, rdsn)
    rt = rdsn.read_text()
    w = rt[rt.find("(wiring"):]
    wires = re.sub(r"\(type (route|protect)\)", "(type fix)", powerfirst._wires_only(w[len("(wiring"):]))
    text = staged.with_wiring(text, wires)
    if FORCED and res.get("standins"):
        from router.fr_keepout import ribbon_standin
        text, info["standins"] = ribbon_standin.apply(text, res["standins"])
    return text, info


def merge_back(out, work: Path) -> dict:
    r = subprocess.run([PY, "-m", "router.fr_keepout.powerfirst_merge", str(work / "ribbon.kicad_pcb"), str(out),
                        str(work / "ribbon_nets.json")], capture_output=True, text=True, timeout=120)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (r.stderr or r.stdout)[-200:]}
