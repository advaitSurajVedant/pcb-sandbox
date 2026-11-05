"""E369 s6 test: full route of one small board with PCB_E329=1 PCB_E369_K=K (optional PCB_PLAN_FORCE=k). Checks the picked variant's
trunks are in the handed-off DSN. usage: e369_route_test.py <board> <K> <force|-> <budget_s>"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e335_lay_search as e5
b, K, force, bud = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
src, inp = e5.board_paths(b)
wd = ROOT / "runs/builder/e369/rt" / (b + "_f" + force); shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
shutil.copy(inp, wd / "input.kicad_pcb")
for e in ("kicad_pro", "kicad_dru"):
    if (src / ("input." + e)).exists():
        shutil.copy(src / ("input." + e), wd / ("input." + e))
a = e5.ap(); des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
env = dict(os.environ, PCB_E369_DES=str(des), PCB_E190="1", PCB_E329="1", PCB_E369_K=K, PCB_PLAN_FORCE="" if force == "-" else force)
FL = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal", "--dangling-clean", "--power-pour-after", "--retry-left"]
with open(wd / "log.txt", "w") as lg:
    subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(wd / "routed.kicad_pcb"), bud, "0"] + FL,
                   cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT)
kept = json.loads((wd / "fr-work/e369-plan/kept.json").read_text())
dsn = (wd / "fr-work/board.dsn").read_text()
nwire = len(re.findall(r"\(wire \(path", dsn))
print(json.dumps(dict(pick=(kept.get("plan_pick") or {}).get("pick"), kept_segments=len(kept["segments"]), dsn_wires=nwire, routed=(wd / "routed.kicad_pcb").exists())))
