"""E286 arm H: Freerouting routes the oracle hard nets alone first (stage 1 of --fr-staged, nets from
runs/builder/e286/<b>_nets.txt via E286_STAGE1_NETS_FILE), that copper is fixed, then the v40 pipeline + own finisher
(PCB_OWN_FINISHER=1, referee argv of own-finisher@v1-e14-c3) routes the rest. Arm B = existing c3 board.
usage: e286_launch.py [--dry] [--boards P8000,PSLab,karabas] [--jobs 3] [--out runs/builder/e286/H]
Output: <out>/<b>/{input,routed}.kicad_pcb, stages/, log.json, drc.json, run.json"""
import json, os, subprocess, sys, time, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"karabas": "pcbench__karabas-nano_karabas-nano-revB", "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator",
          "PSLab": "pcbench__kitspace_PSLab"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
dry = "--dry" in sys.argv
sel = sys.argv[sys.argv.index("--boards") + 1].split(",") if "--boards" in sys.argv else list(BOARDS)
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
OUT = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "runs/builder/e286/H"


def budget(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def argv_for(b, d, bud):
    c = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
    return c + ["--fr-staged"]


def one(b):
    d = OUT / b
    bud = budget(BOARDS[b])
    cmd = argv_for(b, d, bud)
    if dry:
        print(b, "budget", bud, "PCB_STAGES=1", " ".join(cmd[4:]))
        return {}
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(FR / BOARDS[b] / "input.kicad_pcb", d / "input.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", PCB_OWN_FINISHER="1",
               E286_STAGE1_NETS_FILE=str(ROOT / "runs/builder/e286" / (b + "_nets.txt")))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = dict(board=b, budget_s=bud, exit=p.returncode, route_s=round(time.time() - t0, 1))
    if (d / "routed.kicad_pcb").exists():
        dj = d / "drc.json"
        subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj), str(d / "routed.kicad_pcb")], capture_output=True)
        try:
            j = json.loads(dj.read_text())
            r.update(drc=len(j["violations"]), unconnected=len(j.get("unconnected_items", [])))
        except Exception as e:
            r["drc_error"] = str(e)[:80]
    (d / "run.json").write_text(json.dumps(r))
    return r


with ThreadPoolExecutor(jobs) as ex:
    res = list(ex.map(one, sel))
if not dry:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
