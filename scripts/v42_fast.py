"""pcb-7ji9 (informational): v42 = v40 command + --dangling-keep-connected, one board, scored the suite's way.
usage: v42_fast.py OUTDIR BUDGET CPUS board   -> runs, scores (e11 tiers), writes OUTDIR/board/row.json"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

out, budget, cpus, b = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
S = Path("eval/suites/rs/dev-v2-rs2") / f"pcbench__{b}"
CMD = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left", "--dangling-keep-connected"]
d = out / b
d.mkdir(parents=True, exist_ok=True)
for f in S.glob("input.*"):
    shutil.copy(f, d / f.name)
shutil.copy(Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2") / f"pcbench__{b}" / "s0" / "input.kicad_pcb",
            d / "input.kicad_pcb")
t = time.monotonic()
with open(d / "run.log", "w") as lg:
    subprocess.run(["taskset", "-c", cpus, "uv", "run", "python", "-m", "router.fr_keepout",
                    str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0", *CMD],
                   stdout=lg, stderr=subprocess.STDOUT)
rt = round(time.monotonic() - t, 1)
for ext in (".kicad_dru", ".kicad_pro"):
    shutil.copyfile(d / ("input" + ext), d / ("routed" + ext))
row = {"board": b, "runtime_s": rt}
log = (d / "run.log").read_text(errors="replace")
row["log"] = [ln[:300] for ln in log.splitlines() if "dangling-" in ln or "power-pour" in ln or ln.startswith("retry ")][-8:]
if (d / "routed.kicad_pcb").is_file():
    tt = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
    row["clean"] = bool(tt.get("clean_pass"))
    row["tiers"] = {k: v for k, v in tt.items() if k.startswith("T") and not isinstance(v, (dict, list))}
    row["added_zones"] = tt["detail"].get("added_zones")
else:
    row["clean"] = False
(d / "row.json").write_text(json.dumps(row, indent=1))
print(json.dumps({k: row[k] for k in ("board", "runtime_s", "clean")}))
