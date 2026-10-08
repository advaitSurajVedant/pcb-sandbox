"""v15 (pcb-r9e): same-net stubs for pads that starve with no routed copper nearby.

A GND pad can starve on the empty input board (pi-interface J1 pad 6: neighbours' clearances cut all but one thermal
spoke). clear_starved then has nothing to delete and the evaluator strips the zone fill. A short stub from the pad
centre adds a solid connection; usually one direction works, so try 8 and keep the first that lowers the starved
count without raising DRC errors or adding shorts.
"""
from __future__ import annotations

import math
import re
import time
import uuid
from pathlib import Path

from eval import drc, kicad_py, metrics
from router.fr_keepout import legalize

STUB_LEN = 0.9
STUB_ANGLES = (0, 45, 90, 135, 180, 225, 270, 315)
_PAD_NET = re.compile(r"pad [^\[]*\[([^\]]*)\]", re.I)


def targets(report: dict) -> list[tuple[float, float, str | None, str]]:
    """(x, y, layer, net name) for each pad named by a starved_thermal violation."""
    out = []
    for v in report.get("violations") or []:
        if v.get("type") != "starved_thermal" or drc._is_excluded(v):
            continue
        m = legalize._LAYER.search(v.get("description") or "")
        layer = legalize._cu_layer(m.group(1)) if m else None
        for it in v.get("items") or []:
            d = it.get("description") or ""
            pm = _PAD_NET.search(d)
            if "pad" in d.lower() and it.get("pos") and pm:
                out.append((it["pos"]["x"], it["pos"]["y"], layer, pm.group(1)))
    return out


def _check(p, input_board):
    r = drc.run(p, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    return r, len(legalize.starved_pads(r["report"]))


def stub_starved(out, input_board, min_width: float, deadline: float) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns {before, added, tried, after}."""
    out, input_board = Path(out), Path(input_board)
    r0, n0 = _check(out, input_board)
    info = {"before": n0, "added": 0, "tried": 0}
    if not n0:
        return info
    errors0 = r0["errors"]
    seen: set = set()
    cand = out.with_name(out.stem + "-stub.kicad_pcb")
    for (x, y, layer, net) in targets(r0["report"]):
        key = (round(x, 3), round(y, 3))
        if key in seen:
            continue
        seen.add(key)
        text = out.read_text()
        m = re.search(r'\(net (\d+) "' + re.escape(net) + r'"\)', text)
        if not m:
            continue
        w = max(min_width, 0.25)
        for ang in STUB_ANGLES:
            if time.monotonic() > deadline:
                info["timeout"] = True
                cand.unlink(missing_ok=True)
                return info
            x2 = x + STUB_LEN * math.cos(math.radians(ang))
            y2 = y + STUB_LEN * math.sin(math.radians(ang))
            seg = (f'\t(segment\n\t\t(start {x:.4f} {y:.4f})\n\t\t(end {x2:.4f} {y2:.4f})\n\t\t(width {w})\n'
                   f'\t\t(layer "{layer or "F.Cu"}")\n\t\t(net {m.group(1)})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
            cut = text.rstrip().rfind(")")
            cand.write_text(text[:cut] + seg + text[cut:])
            kicad_py.run("refill", cand, cand)
            info["tried"] += 1
            r, n = _check(cand, input_board)
            if n < n0 and r["errors"] <= errors0 and r["shorts"] == 0:
                cand.replace(out)
                n0, errors0 = n, r["errors"]
                info["added"] += 1
                break
    cand.unlink(missing_ok=True)
    info["after"] = n0
    return info
