"""E319 job: route-these-first on PSLab and 120-channel. Arms: C = plain Router v40 (argv of fr-keepout@v40-e14-c2),
O = same + --fr-staged with stage 1 = oracle nets (via-cause opens of v40's autopsy), M = same with the model's top-K nets
(lists: scripts/e319_lists.py -> runs/builder/e319/<b>_{O,M}_nets.txt). Rules: PCB_WITH_RULES=1 on every arm.
Each arm is autopsied into runs/builder/e319/<arm>/<b>/autopsy.json.
usage: e319_job.py [--dry] [--jobs 3] [--arms C,O,M] [--boards PSLab,120ch]
Launch: tools/gpu-run e319 uv run python router/e319_job.py"""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
OUT = ROOT / "runs/builder/e319"
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


dry = "--dry" in sys.argv
jobs = int(arg("--jobs", 3))
arms = arg("--arms", "C,O,M").split(",")
boards = arg("--boards", "PSLab,120ch").split(",")


def budget(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def one(t):
    arm, b = t
    d = OUT / arm / b
    bud = budget(BOARDS[b])
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1")
    if arm != "C":
        cmd.append("--fr-staged")
        env["E286_STAGE1_NETS_FILE"] = str(OUT / f"{b}_{arm}_nets.txt")
    if dry:
        print(arm, b, "budget", bud, env.get("E286_STAGE1_NETS_FILE", "-").split("/")[-1], " ".join(cmd[4:8]))
        return {}
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = dict(arm=arm, board=b, budget_s=bud, exit=p.returncode, route_s=round(time.time() - t0, 1))
    if (d / "routed.kicad_pcb").exists():
        a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input",
                            str(d / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
        (d / "autopsy.json").write_text(a.stdout)
        r["autopsy_exit"] = a.returncode
    (d / "run.json").write_text(json.dumps(r))
    return r


tasks = [(a, b) for b in boards for a in arms]
with ThreadPoolExecutor(jobs) as ex:
    res = list(ex.map(one, tasks))
if not dry:
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
