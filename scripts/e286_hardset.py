"""E286: hard set = nets of the wires-cause open connections of a scored board (autopsy json).
usage: e286_hardset.py [autopsy_dir] [out_dir]; writes <out>/<short>_hard.json (nets, connections) and <out>/<short>_nets.txt"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "runs/autopsy/own-finisher@v1-e14-c3/dev-v2-rs2"
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "runs/builder/e286"
out.mkdir(parents=True, exist_ok=True)
KEY = {"P8000": "P8000_WDC_Emulator_P8000_WDC_Emulator", "PSLab": "kitspace_PSLab",
       "karabas": "karabas-nano_karabas-nano-revB"}
for k, b in KEY.items():
    d = json.loads((src / ("pcbench__" + b + ".json")).read_text())
    conns = [c for c in d["list"] if c["class"] == "wires"]
    nets = sorted({c["net"] for c in conns})
    keep = ("net", "a", "b", "length", "blockers")
    rec = {"board": b, "nets": nets, "connections": [{x: c[x] for x in keep} for c in conns]}
    (out / (k + "_hard.json")).write_text(json.dumps(rec, indent=1))
    (out / (k + "_nets.txt")).write_text("\n".join(nets) + "\n")
    print(k, "opens", d["opens"], "wires", len(conns), "nets", len(nets))
