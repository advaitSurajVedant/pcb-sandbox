"""E482: route in stages by D017's order. Base = fr-keepout v63 (router.fr_keepout with PCB_E190=1 PCB_E329=1
E329_PLAN_DIR=data/trunks PCB_WITH_RULES=1, argv of the v64 candidate minus the v64 module). Arms per board:
PLAINa, PLAINb (same config twice: the noise band), SHORT, ANGLE (--fr-staged; stage 1 = net group from
runs/builder/e482/groups/<b>_<G>_nets.txt via E286_STAGE1_NETS_FILE; stage-1 time share = the group's share of the
board's signal connections via E482_STAGE1_SHARE, clamped 0.1..0.7). Total Freerouting time per board is the same in
every arm (the board's budget). Each arm is autopsied into <out>/<arm>/<b>/autopsy.json.
usage: e482_launch.py [--dry] [--jobs 3] [--arms PLAINa,PLAINb,SHORT,ANGLE] [--boards PSLab,Aleste,120ch,ExG,nunchuk]
Launch: tools/gpu-run e482 uv run python router/e482_launch.py"""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
OUT = ROOT / "runs/builder/e482"
GROUPS = OUT / "groups"
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "Aleste": "pcbench__Aleste-520EX_aleste",
          "120ch": "pcbench__kitspace_120-channel-test-board",
          "ExG": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield", "nunchuk": "pcbench__nunchuk_rf_hw_NunchukRF_V3"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


dry = "--dry" in sys.argv
jobs = int(arg("--jobs", 3))
arms = arg("--arms", "PLAINa,PLAINb,SHORT,ANGLE").split(",")
boards = arg("--boards", ",".join(BOARDS)).split(",")


def budget(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def one(t):
    arm, b = t
    d = OUT / arm / b
    bud = budget(BOARDS[b])
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", PCB_E329="1", E329_PLAN_DIR="data/trunks")
    note = "-"
    if not arm.startswith("PLAIN"):
        g = json.loads((GROUPS / f"{b}.json").read_text())
        share = min(0.7, max(0.1, g[arm]["conns"] / g["signal_conns"]))
        cmd.append("--fr-staged")
        env["E286_STAGE1_NETS_FILE"] = str(GROUPS / f"{b}_{arm}_nets.txt")
        env["E482_STAGE1_SHARE"] = f"{share:.3f}"
        note = f"stage1 nets {g[arm]['nets']} conns {g[arm]['conns']} share {share:.3f}"
    if dry:
        print(arm, b, "budget", bud, "|", note, "|", " ".join(cmd[4:8]), "...", " ".join(cmd[-1:]))
        return {"budget_s": bud}
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = dict(arm=arm, board=b, budget_s=bud, exit=p.returncode, route_s=round(time.time() - t0, 1), note=note)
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
if dry:
    tot = sum(r["budget_s"] for r in res)
    print(f"ETA: {tot} s of Freerouting time over {len(res)} runs / {jobs} jobs = about {tot / jobs / 3600:.1f} h (+ autopsy)")
else:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
