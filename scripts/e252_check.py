"""E252 step 2 (informational): v40 entry point with PCB_OWN_FINISHER=1 on PSLab and one clean board, e14 budget.
usage: e252_check.py <board substr>   -> runs/builder/e252/check-<board>/ (routed, err.log, summary.json)"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
b = [d.name for d in SRC.iterdir() if sys.argv[1] in d.name][0]
w = ROOT / "runs/builder/e252" / ("check-" + b[9:])
w.mkdir(parents=True, exist_ok=True)
for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (SRC / b / "s0" / ("input" + e)).exists():
        shutil.copyfile(SRC / b / "s0" / ("input" + e), w / ("input" + e))
cmd = json.loads((SRC / b / "s0/cpu.json").read_text().splitlines()[0])["cmd"]
bud = [x for x in cmd if x.isdigit()][0]
env = {k: v for k, v in os.environ.items() if not k.startswith("PCB_")}
env["PCB_OWN_FINISHER"] = "1"
t = time.time()
with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
    r = subprocess.run([str(ROOT / ".venv/bin/python"), "-m", "router.fr_keepout", str(w / "input.kicad_pcb"),
                        str(w / "routed.kicad_pcb"), bud, "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
res = {"board": b[9:], "rc": r.returncode, "budget": bud, "runtime_s": round(time.time() - t, 1)}
for e in (".kicad_pro", ".kicad_dru"):
    if (w / ("input" + e)).exists():
        shutil.copyfile(w / ("input" + e), w / ("routed" + e))
try:
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    res["opens_after"] = len(m.autopsy(str(w / "routed.kicad_pcb"), str(w / "input.kicad_pcb"))["list"])
except Exception as ex:  # noqa: BLE001
    res["autopsy_error"] = str(ex)[:100]
(w / "summary.json").write_text(json.dumps(res))
print(json.dumps(res))
