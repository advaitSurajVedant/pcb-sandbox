"""E328 job: does a short run rank two routers as the full runs do? Router v40 cut to a fraction of the e14 budget.
Variants: A = Router v40, the scored launch (eval/jobs/cpu_wrap.py around router.fr_keepout, no PCB_E190, no PCB_WITH_RULES);
B = fr-keepout-v57 (the same + PCB_E190=1). Boards: PSLab, 120ch, P8000, karabas, ExG (dev-v2). Fractions 10% and 25% of
min(14400, max(600, 6 s x required)) (the e14 budget), reps 1 and 2, PCB_STAGES=1, at most 12 processes at once (longest first).
--aleste adds arms T (E322_TRUNKS) and C (plain) on Aleste at 25% only, 1 rep (off by default).
Out: runs/builder/e328/<variant>/<frac>/<rep>/<board>/{input,routed}.kicad_pcb, log.json, err.log, cpu.json, stages/,
autopsy.json (open list with causes), partial.json, run.json.
Options: --dry (print the plan and the wall time), --boards a,b (keys), --fracs 0.1,0.25, --reps 1,2, --budget S (fixed
budget, replaces frac x e14: for the 2-min check), --variants A,B, -j N, --out DIR.
Launch: tools/gpu-run e328 uv run python router/e328_job.py"""
import argparse, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board",
          "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator",
          "karabas": "pcbench__karabas-nano_karabas-nano-revB",
          "ExG": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield",
          "beast": "pcbench__beast-phat_beast-phat", "Aleste": "pcbench__Aleste-520EX_aleste"}
MAIN = ["PSLab", "120ch", "P8000", "karabas", "ExG"]
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
TRUNKS = str(ROOT / "runs/builder/e322_s3/kept.json")

ap = argparse.ArgumentParser()
ap.add_argument("--dry", action="store_true")
ap.add_argument("--aleste", action="store_true")
ap.add_argument("--boards", default=",".join(MAIN))
ap.add_argument("--fracs", default="0.1,0.25")
ap.add_argument("--reps", default="1,2")
ap.add_argument("--variants", default="A,B")
ap.add_argument("--budget", type=float, default=0)
ap.add_argument("--out", default="runs/builder/e328")
ap.add_argument("-j", type=int, default=12)
args = ap.parse_args()
OUT = ROOT / args.out


def e14(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def plan():
    t = []
    for b in args.boards.split(","):
        full = e14(BOARDS[b])
        for v in args.variants.split(","):
            for f in map(float, args.fracs.split(",")):
                for r in args.reps.split(","):
                    bud = int(args.budget) if args.budget else int(round(full * f))
                    t.append(dict(variant=v, frac=f, rep=int(r), board=b, budget_s=bud, full_s=full))
    if args.aleste:
        for v in "TC":
            t.append(dict(variant=v, frac=0.25, rep=1, board="Aleste",
                          budget_s=int(args.budget) or int(9912 * 0.25), full_s=9912))
    return sorted(t, key=lambda x: -x["budget_s"])


def one(t):
    v, b = t["variant"], t["board"]
    d = OUT / v / f"{t['frac']:g}" / str(t["rep"]) / b
    cmd = ["uv", "run", "python", "eval/jobs/cpu_wrap.py", "uv", "run", "python", "-m", "router.fr_keepout",
           str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(t["budget_s"]), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1")
    env.pop("PCB_E190", None)
    env.pop("PCB_WITH_RULES", None)
    if v == "B":
        env["PCB_E190"] = "1"
    if v == "T":
        env["E322_TRUNKS"] = TRUNKS
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = dict(t, exit=p.returncode, route_s=round(time.time() - t0, 1))
    if (d / "routed.kicad_pcb").exists():
        for name, sub in (("autopsy", "board"), ("partial", "partial")):
            a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", sub, str(d / "routed.kicad_pcb"), "--input",
                                str(d / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
            (d / f"{name}.json").write_text(a.stdout)
            r[name + "_exit"] = a.returncode
        try:
            pj = json.loads((d / "partial.json").read_text())
            r["opens"] = pj["connections"] - pj["done"]
            r["live"] = pj.get("live")
            r["score"] = pj.get("score")
        except Exception:
            pass
    (d / "run.json").write_text(json.dumps(r))
    return r


tasks = plan()
tot = sum(t["budget_s"] for t in tasks)
wall = max(max(t["budget_s"] for t in tasks), tot / args.j)
print(f"runs={len(tasks)} sum_budget_s={tot} procs<={args.j} wall_est_s~{int(wall * 1.15)}")
if args.dry:
    for t in tasks:
        print(t)
    sys.exit(0)
with ThreadPoolExecutor(args.j) as ex:
    res = list(ex.map(one, tasks))
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "summary.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
