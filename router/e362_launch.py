"""E362 launcher (E358 arm, layer-name fix): v57's scored launch (PCB_E190=1, PCB_STAGES=1, e14 budget, v57 flags) plus PCB_LAYER_PLAN=1 and
PCB_LAYER_PLAN_FILE = router/e358/<board>/plan.json (nets blocking our 'wires' opens, held to the designer's layer).
2 runs per board, 6 in parallel; out runs/builder/e362/oracle/<board>/r<k>/ (routed.kicad_pcb, stages/, log.json, run.json).
usage: e358_launch.py [--reps 2] [-j 6] [--budget-s N override (smoke)] [--boards karabas,PSLab,P8000]
Launch: tools/gpu-run e362 uv run python router/e358_launch.py"""
import argparse, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SF = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"P8000": "P8000_WDC_Emulator_P8000_WDC_Emulator", "PSLab": "kitspace_PSLab",
          "karabas": "karabas-nano_karabas-nano-revB"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
OUT = ROOT / "runs/builder/e362/oracle"
ap = argparse.ArgumentParser()
ap.add_argument("--reps", type=int, default=2)
ap.add_argument("-j", type=int, default=6)
ap.add_argument("--budget-s", type=int, default=0)
ap.add_argument("--boards", default="karabas,PSLab,P8000")
args = ap.parse_args()


def e14(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def one(t):
    key, rep = t
    short = BOARDS[key]
    bid = "pcbench__" + short
    d = OUT / short / f"r{rep}"
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = SF / bid / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    b = args.budget_s or e14(bid)
    cmd = ["uv", "run", "python", "eval/jobs/cpu_wrap.py", "uv", "run", "python", "-m", "router.fr_keepout",
           str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(b), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1", PCB_E190="1", PCB_LAYER_PLAN="1",
               PCB_LAYER_PLAN_FILE=str(ROOT / "router/e358" / short / "plan.json"))
    env.pop("PCB_WITH_RULES", None)
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = {"board": short, "rep": rep, "budget_s": b, "exit": p.returncode, "route_s": round(time.time() - t0, 1)}
    if (d / "routed.kicad_pcb").exists():
        for name, sub in (("autopsy", "board"), ("partial", "partial")):
            a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", sub, str(d / "routed.kicad_pcb"), "--input",
                                str(d / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
            (d / f"{name}.json").write_text(a.stdout)
        try:
            pj = json.loads((d / "partial.json").read_text())
            r.update(opens=pj["connections"] - pj["done"], live=pj.get("live"), score=pj.get("score"))
            ap_ = json.JSONDecoder().raw_decode((d / "autopsy.json").read_text())[0]
            r["causes"] = ap_.get("classes")
        except Exception as ex:
            r["read_err"] = str(ex)
    (d / "run.json").write_text(json.dumps(r))
    return r


jobs = [(k, r) for r in range(1, args.reps + 1) for k in args.boards.split(",")]
with ThreadPoolExecutor(args.j) as ex:
    res = list(ex.map(one, jobs))
(OUT / "rows.json").write_text(json.dumps(res))
print(json.dumps(res)[:1500])
