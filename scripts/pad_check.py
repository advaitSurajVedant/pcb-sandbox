"""Pad check (pcb-6ba): KiCad DRC on a placed, unrouted board; items of type shorting_items, clearance or
hole_clearance whose two items are pads of two different footprints, at least one free, are conflicts.
Items between two fixed parts are input errors (listed, not counted).

usage: uv run python scripts/pad_check.py PLACED.kicad_pcb FIXED.json [RULES_FROM_BOARD]   -> one JSON line
import: pad_check(placed, fixed_json, rules_from=None) -> {"conflicts": n, "input_errors": n, "pairs": [...], ...}
"""
import json
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
KICAD_PYTHON, KICAD_VERSION = "/usr/bin/python3", "9.0.8"
TYPES = {"shorting_items", "clearance", "hole_clearance"}
_MAP = r"""
import json, sys, pcbnew
assert pcbnew.Version().split("+")[0] == sys.argv[1]
b = pcbnew.LoadBoard(sys.argv[2])
out = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        th = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
        out[p.m_Uuid.AsString()] = [fp.m_Uuid.AsString(), fp.GetReference(), 1 if fp.IsFlipped() else 0, th]
print(json.dumps(out))
"""


def pad_check(placed, fixed_json, rules_from=None):
    from eval import drc, metrics
    fixed = {f["uuid"] for f in json.load(open(fixed_json))["fixed"]}
    res = drc.run(placed, rules_from=rules_from or placed, severity_overrides=metrics.POLICY, return_report=True)
    rep = res["report"]
    p = subprocess.run([KICAD_PYTHON, "-c", _MAP, KICAD_VERSION, str(placed)], capture_output=True, text=True, timeout=300)
    pm = json.loads([x for x in p.stdout.splitlines() if x.startswith("{")][-1])
    conf, inerr = [], []
    for v in rep.get("violations", []):
        if v.get("type") not in TYPES or len(v.get("items", [])) != 2:
            continue
        a, b = (pm.get(i["uuid"]) for i in v["items"])
        if a is None or b is None or a[0] == b[0]:
            continue
        row = {"type": v["type"], "a": a[1], "b": b[1], "side_a": "FB"[a[2]], "side_b": "FB"[b[2]],
               "th_a": a[3], "th_b": b[3], "free_a": a[0] not in fixed, "free_b": b[0] not in fixed,
               "pos": v["items"][0].get("pos")}
        (conf if (row["free_a"] or row["free_b"]) else inerr).append(row)
    return {"conflicts": len(conf), "input_errors": len(inerr), "pairs": conf, "input_error_pairs": inerr}


if __name__ == "__main__":
    r = pad_check(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    print(json.dumps(r))
