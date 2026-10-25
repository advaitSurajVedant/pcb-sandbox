"""E084 step 6 dry: run the registered fr-keepout command (v51 = v40 + --learned-vias) on one starter, 600 s, PCB_STAGES=1.
usage: uv run python scripts/e084_dry.py <board-short>   -> runs/builder/e084/dry/<short>/{out.kicad_pcb,log.txt,row.json}"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

short = sys.argv[1]
root = Path(".").resolve()
d = root / "runs/builder/e084/dry" / short
d.mkdir(parents=True, exist_ok=True)
inp = root / ("runs/eval/fr-keepout@v40-e11-r3/dev-v2-rs2/pcbench__%s/s0/input.kicad_pcb" % short)
cmd = json.loads((root / "router/candidates/fr-keepout.json").read_text())["command"]
out = d / "out.kicad_pcb"
cmd = [str(inp) if x == "{input}" else str(out) if x == "{output}" else (sys.argv[2] if len(sys.argv) > 2 else "600") if x == "{budget_s}" else "0" if x == "{seed}" else x
       for x in cmd]
t0 = time.time()
with open(d / "log.txt", "w") as lg:
    r = subprocess.run(cmd, cwd=root, env={**os.environ, "PCB_STAGES": "1"}, stdout=lg, stderr=subprocess.STDOUT)
sec = round(time.time() - t0, 1)
sys.path.insert(0, str(root))
from eval import metrics  # noqa: E402
t = metrics.tiers(str(inp), str(out))
row = {"board": short, "rc": r.returncode, "sec": sec, "shorts": t.get("T1_shorts"), "drc": t.get("T3_drc_errors"),
       "unconnected": (t.get("detail") or {}).get("required_joins"), "integrity": t.get("T0_integrity_ok"),
       "flags": t.get("flags"), "err": str((t.get("detail") or {}).get("error"))[:150]}
log = open(d / "log.txt", errors="replace").read()
for ln in log.splitlines():
    if ln.startswith("learned-vias:"):
        row["learned_vias"] = json.loads(ln.split(":", 1)[1])
row["stages"] = (d / "stages" / "trace.jsonl").read_text().count("\n") if (d / "stages" / "trace.jsonl").exists() else 0
(d / "row.json").write_text(json.dumps(row, default=str))
print(json.dumps(row, default=str)[:900])
