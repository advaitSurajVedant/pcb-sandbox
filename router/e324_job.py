"""E324 + E322 job. E324: Router v40 on PSLab and 120-channel, today's code. Arm A = E319 control command and env
(PCB_WITH_RULES=1, PCB_E190=1, direct call). Arm B = the scored suite's command: eval/jobs/cpu_wrap.py around the same argv
and none of those two env vars (the scored candidate.log has no e190 line). 2 reps each. E322: arms T (E322_TRUNKS) and C on Aleste.
All 10 runs in parallel, PCB_STAGES=1. Out: runs/builder/e324/<arm>-<rep>/<b>/, runs/builder/e322/{T,C}/.
Launch: tools/gpu-run e324 uv run python router/e324_job.py   (--dry prints the commands)"""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board",
          "Aleste": "pcbench__Aleste-520EX_aleste"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
TRUNKS = str(ROOT / "runs/builder/e322_s3/kept.json")
dry = "--dry" in sys.argv


def budget(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def one(t):
    arm, rep, b = t
    if b == "Aleste":
        d, bud = ROOT / "runs/builder/e322" / arm, 9912
    else:
        d, bud = ROOT / "runs/builder/e324" / f"{arm}-{rep}" / b, budget(BOARDS[b])
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1")
    if arm == "B":
        cmd = ["uv", "run", "python", "eval/jobs/cpu_wrap.py"] + cmd
        env.pop("PCB_E190", None)
        env.pop("PCB_WITH_RULES", None)
    else:
        env.update(PCB_WITH_RULES="1", PCB_E190="1")
    if arm == "T":
        env["E322_TRUNKS"] = TRUNKS
    if dry:
        print(arm, rep, b, bud, " ".join(cmd[:8]), [k for k in ("PCB_E190", "PCB_WITH_RULES", "E322_TRUNKS") if k in env])
        return {}
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = dict(arm=arm, rep=rep, board=b, budget_s=bud, exit=p.returncode, route_s=round(time.time() - t0, 1))
    if (d / "routed.kicad_pcb").exists():
        a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input",
                            str(d / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
        (d / "autopsy.json").write_text(a.stdout)
        r["autopsy_exit"] = a.returncode
    (d / "run.json").write_text(json.dumps(r))
    return r


tasks = [("T", 1, "Aleste"), ("C", 1, "Aleste")] + [(a, r, b) for b in ("PSLab", "120ch") for a in "AB" for r in (1, 2)]
with ThreadPoolExecutor(10) as ex:
    res = list(ex.map(one, tasks))
if not dry:
    (ROOT / "runs/builder/e324/summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
