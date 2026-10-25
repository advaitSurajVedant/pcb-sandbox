"""E095 (opt-in `--power-first`, default off): on boards over MIN_PADS pads, lay the power nets with our own grid router
before Freerouting (powerfirst_lay.py, /usr/bin/python3 for pcbnew), hand that copper to Freerouting as fixed wiring with
the power nets out of its network, and put the copper back after the SES import (powerfirst_merge.py).
Boards at or under MIN_PADS pads (all of dev-v2 but Aleste) are untouched."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from eval import kicad_py
from router.fr_keepout import netorder, staged

ENABLED = False
MIN_PADS = 1000
PITCH_MM = 0.2
LAY_BUDGET_S = 120.0
PY = "/usr/bin/python3"


def pad_count(path) -> int:
    return len(re.findall(r"\(pad ", Path(path).read_text(errors="replace")))


def applies(path) -> bool:
    return ENABLED and pad_count(path) > MIN_PADS


def _wires_only(body: str) -> str:
    out, depth, cur = [], 0, ""
    for ch in body:
        if depth == 0 and ch != "(":
            continue
        cur += ch
        depth += (ch == "(") - (ch == ")")
        if depth == 0:
            if cur.startswith(("(wire", "(via")):
                out.append("    " + cur.replace("\n", " "))
            cur = ""
    return "\n".join(out)


def prepare(board, text: str, work: Path) -> tuple[str, dict]:
    """-> (DSN text with the power nets out of the network and their copper as fixed wiring, info)."""
    power_pcb = work / "power.kicad_pcb"
    r = subprocess.run([PY, "-m", "router.fr_keepout.powerfirst_lay", str(board), str(power_pcb), str(LAY_BUDGET_S),
                        str(PITCH_MM)], capture_output=True, text=True, timeout=LAY_BUDGET_S + 60)
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return text, {"applied": False, "error": (r.stderr or r.stdout)[-200:]}
    power = res["power"]
    info = {"applied": True, "power_nets": power, "lay_s": res["time_s"],
            "joined": sum(v["joined"] for v in res["nets"].values()),
            "failed": sum(v["failed"] + v["left_unvisited"] for v in res["nets"].values())}
    (work / "power_nets.json").write_text(json.dumps(power))
    pdsn = work / "power.dsn"
    kicad_py.run("export-dsn", power_pcb, pdsn)
    pt = pdsn.read_text()
    w = pt[pt.find("(wiring"):]
    wires = re.sub(r"\(type (route|protect)\)", "(type fix)", _wires_only(w[len("(wiring"):]))
    n0 = text.find("(network")
    names = {nm for _, _, nm in netorder._blocks(text, n0, text.find("(class", n0))}
    text = staged.only_nets(text, names - set(power))
    text = staged.with_wiring(text, wires)
    info["wires"], info["vias"] = wires.count("(wire"), wires.count("(via")
    return text, info


def merge_back(out, work: Path) -> dict:
    r = subprocess.run([PY, "-m", "router.fr_keepout.powerfirst_merge", str(work / "power.kicad_pcb"), str(out),
                        str(work / "power_nets.json")], capture_output=True, text=True, timeout=120)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (r.stderr or r.stdout)[-200:]}
