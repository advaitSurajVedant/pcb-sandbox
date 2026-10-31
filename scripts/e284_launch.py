"""E284 full-board arms: karabas-nano, srambo, P8000 x off/all/gated, seed 0, Router v40 flags, e14 time plan
(budget = min(14400, max(600, 6 x required)), PCB_STAGES=1, PCB_WITH_RULES=1, PCB_E190=1, as e216_job.py).
Gate: runs/builder/e284/<b>_gate.json (scripts/e284_gate.py on the lanes-off bundle-only run); P8000 has no bundles in
dev-v2 -> empty gate (gated == off lanes). The gate file is keyed by net names, so it applies to the full board as is.
usage: e284_launch.py [--dry] [--jobs 9] [--out runs/builder/e284/full]
Launch (step 2): tools/gpu-run e284full uv run python scripts/e284_launch.py --jobs 9
Output: <out>/<board>/<arm>/{input,routed}.kicad_pcb, log.json, drc.json, run.json; <out>/summary.json and summary.md"""
import json, os, subprocess, sys, time, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"karabas": "pcbench__karabas-nano_karabas-nano-revB", "srambo": "pcbench__srambo_1_srambo_1",
          "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ARMS = ("off", "all", "gated")
dry = "--dry" in sys.argv
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 9
OUT = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "runs/builder/e284/full"


def budget(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def argv_for(b, arm, d, bud):
    c = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
    if arm == "all":
        c += ["--lane-ribbon", "all"]
    elif arm == "gated":
        c += ["--lane-ribbon", "gated", "--lane-gate", str(OUT / b / "gate.json")]
    return c


def gate_for(b):
    g = ROOT / "runs/builder/e284" / (b + "_gate.json")
    return json.loads(g.read_text()) if g.exists() else {}


def one(b, arm):
    d = OUT / b / arm
    bud = budget(BOARDS[b])
    cmd = argv_for(b, arm, d, bud)
    if dry:
        print(b, arm, "budget", bud, "PCB_STAGES=1", " ".join(cmd[4:]))
        return {}
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(FR / BOARDS[b] / "input.kicad_pcb", d / "input.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1")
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
    return r


if not dry:
    for b in BOARDS:
        (OUT / b).mkdir(parents=True, exist_ok=True)
        (OUT / b / "gate.json").write_text(json.dumps(gate_for(b)))
with ThreadPoolExecutor(jobs) as ex:
    res = list(ex.map(lambda t: one(*t), [(b, a) for b in BOARDS for a in ARMS]))
if not dry:
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    rows = ["| board | arm | unconnected | DRC | route s |", "|---|---|---|---|---|"]
    rows += ["| %s | %s | %s | %s | %s |" % (r["board"], r["arm"], r.get("unconnected"), r.get("drc"), r["route_s"]) for r in res]
    (OUT / "summary.md").write_text("\n".join(rows) + "\n")
    print("done", len(res))
