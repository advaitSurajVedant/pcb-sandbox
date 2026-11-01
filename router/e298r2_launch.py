"""E298 round 2 on srambo: waits for the chain job's last 'exit' line, then routes with rollback + round 2.
Output: runs/builder/e298/srambo/r2/. Same flags as e295_launch.py."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAIN = ROOT / "runs/jobs/chain-e298-e297-20261031-175206/out.log"
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
bid, bud = "pcbench__srambo_1_srambo_1", 752
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
d = ROOT / "runs/builder/e298/srambo/r2"
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
cmd += ["--lane-ribbon", "all", "--lane-keep"]
if "--dry" in sys.argv:
    print(" ".join(cmd[4:]))
    sys.exit(0)
while "part 2 e297 noise exit" not in (CHAIN.read_text() if CHAIN.exists() else ""):
    time.sleep(30)
d.mkdir(parents=True, exist_ok=True)
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    s = FR / bid / ("input" + ext)
    if s.exists():
        shutil.copy(s, d / ("input" + ext))
env = dict(os.environ, E295_CAP="1", E295_TIGHT="1", E298_ROLLBACK="1", E298_ROUND2="1", PCB_STAGES="1",
           PCB_WITH_RULES="1", PCB_E190="1")
t0 = time.time()
with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
r = dict(board="srambo", arm="r2", budget_s=bud, exit=p.returncode, route_s=round(time.time() - t0, 1))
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
