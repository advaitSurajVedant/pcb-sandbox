"""pcb-w2nj: the pin command (fr-keepout v21 = v22 flag off) on the stored placed board of LED_port-status with
FR_KEEPOUT_KEEP set, so the pre_fallback and pre_cleanup boards are saved. usage: led_open_run.py r1|r2
(run under taskset -c 8-15,24-31). Informational."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rep = sys.argv[1]
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))   # = taskset -c 8-15,24-31, inherited by the child
B = "LED_port-status_LED_port-status"
src = ROOT / ("runs/eval/placement-v4-place-v2-e7-%s/place-v2/%s" % (rep, B))
d = ROOT / "runs/builder/led-open" / ("run-" + rep)
d.mkdir(parents=True, exist_ok=True)
for ext in (".kicad_pcb", ".kicad_pro"):
    shutil.copy(src / ("placed" + ext), d / ("in" + ext))
env = dict(os.environ, FR_KEEPOUT_KEEP=str(d / "keep"))
p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "in.kicad_pcb"),
                    str(d / "out.kicad_pcb"), "300.0", "0"],
                   cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
(d / "stdout.txt").write_text(p.stdout[-20000:])
(d / "stderr.txt").write_text(p.stderr[-5000:])
print(json.dumps({"rc": p.returncode, "out_tail": p.stdout[-300:]}))
