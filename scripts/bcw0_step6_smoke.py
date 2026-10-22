"""pcb-bcw0 step 6 wiring smoke: v37's registered command on Horticulture, short budget, foreground (builder, informational)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

R = Path("/home/advait/pcb-sandbox")
B = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
d = R / "runs/builder/pcb-bcw0/smoke6"
d.mkdir(parents=True, exist_ok=True)
for f in (R / "eval/suites/rs/dev-v2-rs2" / B).glob("input.*"):
    shutil.copy(f, d / f.name)
shutil.copy(R / "runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2" / B / "s0/input.kicad_pcb", d / "input.kicad_pcb")
cand = json.loads((R / "router/candidates/fr-keepout.json").read_text())
budget = sys.argv[1] if len(sys.argv) > 1 else "240"
cmd = [c.replace("{input}", str(d / "input.kicad_pcb")).replace("{output}", str(d / "routed.kicad_pcb"))
       .replace("{budget_s}", budget).replace("{seed}", "0") for c in cand["command"]]
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=500)
(d / "out.log").write_text(p.stdout)
(d / "err.log").write_text(p.stderr)
lines = [ln for ln in p.stderr.splitlines() if "dangling-clean" in ln]
print(json.dumps({"exit": p.returncode, "cmd_tail": cmd[-3:], "line": lines[-1:] or None, "out_tail": p.stdout[-200:]}))
