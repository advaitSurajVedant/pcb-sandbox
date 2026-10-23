"""(copy for pcb-oz62 1c) usage: one.py SETTING(v37|v38) REP. Stored Freerouting result stands in for the first Freerouting call;
every later stage runs for real with the command's own budget. Informational (builder)."""
import glob, json, runpy, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
setting, rep = sys.argv[1], sys.argv[2]
S = Path(glob.glob("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2/pcbench__Horticulture*/s0")[0])
D = Path("runs/builder/fr-keepout-v43/rerun") / f"{setting}-{rep}"
D.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
    shutil.copy(S / f, D / f)
SES, LOG = S / "fr-work/board.ses", S / "fr-work/freerouting.log"
real = subprocess.run
def fake(cmd, *a, **k):
    if isinstance(cmd, list) and any(str(c).endswith("/board.dsn") for c in cmd) and "-do" in cmd:
        w = Path(k["cwd"]); shutil.copy(SES, w / "board.ses"); shutil.copy(LOG, w / "freerouting.log")
        return subprocess.CompletedProcess(cmd, 0)
    return real(cmd, *a, **k)
subprocess.run = fake
base = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal", "--dangling-clean"]
budget = "560" if setting == "v37" else "530"
extra = [] if setting == "v37" else ["--power-pour"]
sys.argv = ["router.fr_keepout", str(D / "input.kicad_pcb"), str(D / "routed.kicad_pcb"), budget, "0", *base, *extra]
t = time.time()
with open(D / "run.log", "w") as lg:
    so, sys.stdout = sys.stdout, lg
    se, sys.stderr = sys.stderr, lg
    try:
        runpy.run_module("router.fr_keepout", run_name="__main__")
    finally:
        sys.stdout, sys.stderr = so, se
print(setting, rep, round(time.time() - t), flush=True)
