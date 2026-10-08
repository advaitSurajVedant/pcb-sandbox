"""Informational probe (pcb-7nx): fr-keepout on data/boards/<name>/input -> runs/builder/7nx/<tag>/<name>/, scored by
eval.metrics.tiers. Prints one JSON line.   uv run python scripts/probe_l3.py <name> [budget_s=120] [tag=a]
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

name = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "120"
tag = sys.argv[3] if len(sys.argv) > 3 else "a"
src = Path("data/boards") / name
dst = Path("runs/builder/7nx") / tag / name
dst.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval.suites import build  # noqa: E402

build.make_case(src / "reference.kicad_pcb", dst)   # KiCad-normalized case, as the referee suites do
t0 = time.time()
p = subprocess.run([sys.executable, "-m", "router.fr_keepout", str(dst / "input.kicad_pcb"),
                    str(dst / "routed.kicad_pcb"), budget, "0"], capture_output=True, text=True)
secs = round(time.time() - t0, 1)
(dst / "err.txt").write_text(p.stderr)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval import metrics  # noqa: E402

t = metrics.tiers(dst / "input.kicad_pcb", dst / "routed.kicad_pcb", secs)
d = t["detail"]
print(json.dumps({"board": name, "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"],
                  "T3": t["T3_drc_errors"], "clean": t["clean_pass"], "secs": secs,
                  "unconnected": d.get("unconnected") if isinstance(d, dict) else None}))
