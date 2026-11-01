"""E295 (E291 srambo run + E295_CAP=1) with --lane-keep (whole lane copper back, lane wins clashes). Same inputs/flags as E284.
usage: e291_launch.py <srambo|karabas> [--dry]
  srambo : lane-ribbon all, budget 752 s -> runs/builder/e295/full/srambo/all/
  karabas: lane-ribbon gated (gate runs/builder/e284/full/karabas/gate.json), budget 3674 s -> .../karabas/gated/
PCB_STAGES=1, PCB_WITH_RULES=1, PCB_E190=1 as e284_launch.py."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
B = {"karabas": ("pcbench__karabas-nano_karabas-nano-revB", "gated", 3674),
     "srambo": ("pcbench__srambo_1_srambo_1", "all", 752)}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
b = sys.argv[1]
bid, arm, bud = B[b]
d = ROOT / ("runs/builder/e298" if os.environ.get("E298_ROLLBACK") == "1" else "runs/builder/e295/full") / b / arm
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
cmd += ["--lane-ribbon", arm, "--lane-keep"]
if arm == "gated":
    cmd += ["--lane-gate", str(ROOT / "runs/builder/e284/full" / b / "gate.json")]
if "--dry" in sys.argv:
    print(" ".join(cmd[4:]))
    sys.exit(0)
d.mkdir(parents=True, exist_ok=True)
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    s = FR / bid / ("input" + ext)
    if s.exists():
        shutil.copy(s, d / ("input" + ext))
env = dict(os.environ, E295_CAP="1", E295_TIGHT="1", PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1")
t0 = time.time()
with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
r = dict(board=b, arm=arm, budget_s=bud, exit=p.returncode, route_s=round(time.time() - t0, 1))
if (d / "routed.kicad_pcb").exists():
    dj = d / "drc.json"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj), str(d / "routed.kicad_pcb")], capture_output=True)
    try:
        j = json.loads(dj.read_text())
        r.update(drc=len(j["violations"]), unconnected=len(j.get("unconnected_items", [])))
    except Exception as e:
        r["drc_error"] = str(e)[:80]
(d / "run.json").write_text(json.dumps(r))
print(json.dumps(r))
