"""pcb-fhis: v40's command with the stored v40 r1 Freerouting result as the first call; usage: OFF|ON REP.
ON adds --dangling-keep-connected. Informational (builder)."""
import glob, re, runpy, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
mode, rep = sys.argv[1], sys.argv[2]
S = Path(glob.glob("runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2/pcbench__Horticulture*/s0")[0])
D = Path("runs/builder/fr-keepout-near/guard") / (mode + "-" + rep)
D.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
    shutil.copy(S / f, D / f)
for e in ("kicad_dru", "kicad_pro"):
    shutil.copy(S / ("input." + e), D / ("routed." + e))
SES, LOG = S / "fr-work/board.ses", S / "fr-work/freerouting.log"
first = float(re.search(r"elapsed: ([\d.]+) seconds", LOG.read_text()).group(1))
real = subprocess.run


def fake(cmd, *a, **k):
    if isinstance(cmd, list) and any(str(c).endswith("/board.dsn") for c in cmd) and "-do" in cmd:
        w = Path(k["cwd"])
        shutil.copy(SES, w / "board.ses")
        shutil.copy(LOG, w / "freerouting.log")
        return subprocess.CompletedProcess(cmd, 0)
    return real(cmd, *a, **k)


subprocess.run = fake
flags = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
if mode == "ON":
    flags.append("--dangling-keep-connected")
budget = 560.0 - first
print("first-call wall s", first, "budget", budget, flush=True)
sys.argv = ["router.fr_keepout", str(D / "input.kicad_pcb"), str(D / "routed.kicad_pcb"), str(budget), "0"] + flags
t = time.time()
with open(D / "run.log", "w") as lg:
    so, sys.stdout = sys.stdout, lg
    se, sys.stderr = sys.stderr, lg
    try:
        runpy.run_module("router.fr_keepout", run_name="__main__")
    finally:
        sys.stdout, sys.stderr = so, se
print(mode, rep, round(time.time() - t), flush=True)
