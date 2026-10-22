"""pcb-axzf (informational): v39 = v37 command + --power-pour-after, one board.
usage: v39_fast.py OUTDIR BUDGET CPUS board   -> runs, scores (e11 tiers), writes OUTDIR/board/row.json"""
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

out, budget, cpus, b = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
S = Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2") / f"pcbench__{b}" / "s0"
CMD = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after"]
d = out / b
d.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
    shutil.copy(S / f, d / f)
t = time.monotonic()
with open(d / "run.log", "w") as lg:
    subprocess.run(["taskset", "-c", cpus, "uv", "run", "python", "-m", "router.fr_keepout",
                    str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0", *CMD],
                   stdout=lg, stderr=subprocess.STDOUT)
rt = round(time.monotonic() - t, 1)
shutil.copyfile(d / "input.kicad_dru", d / "routed.kicad_dru")
shutil.copyfile(d / "input.kicad_pro", d / "routed.kicad_pro")
row = {"board": b, "runtime_s": rt}
log = (d / "run.log").read_text(errors="replace")
row["pour_log"] = [ln[:300] for ln in log.splitlines() if "power-pour" in ln][-2:]
if (d / "routed.kicad_pcb").is_file():
    tt = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
    row["clean"] = bool(tt.get("clean_pass"))
    row["T2"] = tt.get("T2_legal_completion")
    row["tiers"] = {k: v for k, v in tt.items() if k.startswith("T") and not isinstance(v, (dict, list))}
else:
    row["clean"] = False
(d / "row.json").write_text(json.dumps(row, indent=1))
print(json.dumps({k: row[k] for k in ("board", "runtime_s", "clean")}))
