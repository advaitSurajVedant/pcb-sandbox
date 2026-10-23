"""pcb-w016 (informational): v48 = v40 command + --detour-retry. usage: v48_fast.py route|score OUTDIR BUDGET
route: the 4 boards in parallel (CPUs split in 4 groups of 4 of 0-7,16-23 style: 8 each is not needed), score: e11 tiers."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")

mode, out, budget = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
BOARDS = ["pwm-2420-lus_pwm-2420-lus", "mppt-2420-hc_mppt-2420-hc", "badge2016_Badge_init", "kitspace_flypi"]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
STORE = Path("runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2")
CPUS = ["0-3", "4-7", "16-19", "20-23"]

if mode == "route":
    procs = []
    for b, cpus in zip(BOARDS, CPUS):
        d = out / b
        d.mkdir(parents=True, exist_ok=True)
        for f in (STORE / f"pcbench__{b}" / "s0").glob("input.*"):
            shutil.copy(f, d / f.name)
        lg = open(d / "run.log", "w")
        procs.append((b, d, time.monotonic(), subprocess.Popen(
            ["taskset", "-c", cpus, "uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
             str(d / "routed.kicad_pcb"), budget, "0", *V40, "--detour-retry"], stdout=lg, stderr=subprocess.STDOUT)))
    for b, d, t, p in procs:
        p.wait()
        (d / "runtime.txt").write_text(str(round(time.monotonic() - t, 1)))
        print(b, (d / "runtime.txt").read_text())
else:
    from eval import metrics
    for b in BOARDS:
        d = out / b
        for ext in (".kicad_dru", ".kicad_pro"):
            shutil.copyfile(d / ("input" + ext), d / ("routed" + ext))
        row = {"board": b, "runtime_s": float((d / "runtime.txt").read_text())}
        log = (d / "run.log").read_text(errors="replace")
        row["log"] = [ln[:200] for ln in log.splitlines() if "detour_retry" in ln or ln.startswith("retry ")]
        tt = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
        row["clean"] = bool(tt.get("clean_pass"))
        row["opens"] = tt["detail"].get("unconnected_legal")
        row["counted"] = tt["detail"].get("counted_types")
        (d / "row.json").write_text(json.dumps(row))
        print(json.dumps(row)[:400])
