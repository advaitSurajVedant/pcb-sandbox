"""pcb-vmu9 (informational): v46 = v44 command + --dangling-trim-overhang + --post-retries 2, one board.
usage: v46_fast.py route|score OUTDIR BUDGET CPUS board
route: copies the input, runs the router (stdout/err to run.log). score: scores the suite's way (e11 tiers), writes row.json."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")

mode, out, budget, cpus, b = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
S = Path("eval/suites/rs/dev-v2-rs2") / f"pcbench__{b}"
BASE = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
        "--dangling-clean", "--power-pour-after", "--retry-left", "--dangling-keep-connected"]  # = v44's command
CMD = [*BASE, "--dangling-trim-overhang", "--post-retries", "2"]
d = out / b
d.mkdir(parents=True, exist_ok=True)
if mode == "route":
    for f in S.glob("input.*"):
        shutil.copy(f, d / f.name)
    shutil.copy(Path("runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2") / f"pcbench__{b}" / "s0" / "input.kicad_pcb",
                d / "input.kicad_pcb")
    t = time.monotonic()
    with open(d / "run.log", "w") as lg:
        subprocess.run(["taskset", "-c", cpus, "uv", "run", "python", "-m", "router.fr_keepout",
                        str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0", *CMD],
                       stdout=lg, stderr=subprocess.STDOUT)
    (d / "runtime.txt").write_text(str(round(time.monotonic() - t, 1)))
    print(b, (d / "runtime.txt").read_text())
else:
    from eval import metrics
    for ext in (".kicad_dru", ".kicad_pro"):
        shutil.copyfile(d / ("input" + ext), d / ("routed" + ext))
    row = {"board": b, "runtime_s": float((d / "runtime.txt").read_text())}
    log = (d / "run.log").read_text(errors="replace")
    row["log"] = [ln[:300] for ln in log.splitlines()
                  if "dangling" in ln or "fallback" in ln or "post-retry" in ln or "retry " in ln][-14:]
    if (d / "routed.kicad_pcb").is_file():
        tt = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
        row["clean"] = bool(tt.get("clean_pass"))
        row["tiers"] = {k: v for k, v in tt.items() if k.startswith("T") and not isinstance(v, (dict, list))}
        row["opens"] = tt["detail"].get("unconnected_legal")
        row["counted"] = tt["detail"].get("counted_types")
    else:
        row["clean"] = False
    (d / "row.json").write_text(json.dumps(row, indent=1))
    print(json.dumps({k: row.get(k) for k in ("board", "runtime_s", "clean", "opens", "counted")}))
