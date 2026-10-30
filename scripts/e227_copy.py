"""E227 copy check: copy designer bundle-net copper onto input, DRC the result. usage: e227_copy.py <board> <fix|free>"""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
b, mode = sys.argv[1], sys.argv[2]
d = ROOT / "runs/builder/e227" / b
d.mkdir(parents=True, exist_ok=True)
r = subprocess.run(["/usr/bin/python3", "router/e227_handoff.py", f"runs/structure-freeze/dev-v2-rs2/pcbench__{b}/input.kicad_pcb",
                    f"runs/fixtures/{b}/raw.kicad_pcb", str(d / f"{mode}.kicad_pcb"), mode, str(d / f"{mode}.json")],
                   cwd=ROOT, capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
                str(d / f"{mode}_drc.json"), str(d / f"{mode}.kicad_pcb")], cwd=ROOT, capture_output=True)
try:
    j = json.load(open(d / f"{mode}_drc.json"))
    print(b, "DRC", dict(Counter(v["type"] for v in j["violations"])), "unconnected", len(j.get("unconnected_items", [])))
except Exception as e:
    print("drc fail", e)
