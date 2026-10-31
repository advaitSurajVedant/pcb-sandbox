"""E253 row: one arm's numbers (informational).
usage: python3 scripts/e253_row.py <routed.kicad_pcb> <input.kicad_pcb> [label] [seconds]
Prints one JSON line: opens by cause, shorts, DRC errors, vias, P8000 bundle share, seconds."""
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
routed, inp = sys.argv[1], sys.argv[2]
label = sys.argv[3] if len(sys.argv) > 3 else routed
secs = sys.argv[4] if len(sys.argv) > 4 else ""
tmp = Path(os.environ.get("TMPDIR", tempfile.gettempdir()))


def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)


aj, bj, dj = tmp / "e253_a.json", tmp / "e253_b.json", tmp / "e253_d.json"
run("python3", "tools/autopsy.py", "board", routed, "--input", inp, "--json", str(aj))
run("python3", "tools/autopsy.py", "bundles", inp, "--routed", routed, "--json", str(bj))
run("tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "--output", str(dj), routed)
a, b = json.load(open(aj)), json.load(open(bj))
d = json.load(open(dj))
types = Counter(v.get("type") for v in d.get("violations", []))
row = {"label": label, "opens": a["opens"], "by_cause": dict(Counter(o["class"] for o in a["list"])),
       "connections": a["connections"], "live": a["live"], "vias": a["vias"],
       "shorts": types.get("shorting_items", 0), "drc_errors": sum(types.values()), "drc_types": dict(types),
       "bundle_ours_mm": b["ours_mm"], "bundle_vias": b["ours_vias"], "bundle_vias_in_rows": b["ours_vias_grouped"],
       "seconds": secs}
print(json.dumps(row))
