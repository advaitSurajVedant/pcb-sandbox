"""E225 step 1 job: one board, one arm. usage: e225_job.py <short board name, e.g. kitspace_Control_20Board> <F|A>
Arm A: router/bundle_after.py on v40's e14-c2 board (--cross-cost 6 --max-cut 8, accept-or-restore per bundle).
Arm F: core trunk ALL lays ribbons on the input, then Router v40 (e14 time plan) routes the rest.
Both: DRC, autopsy, bundles (vs designer raw). Out: runs/builder/e225/<board>/<arm>/run.json (+ last line on stdout)."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
short, arm = sys.argv[1], sys.argv[2]
bid = "pcbench__" + short
EV = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2" / bid / "s0"
SF = ROOT / "runs/structure-freeze/dev-v2-rs2" / bid
DES = ROOT / "runs/fixtures" / short / "raw.kicad_pcb"
W = ROOT / "runs/builder/e225" / bid
D = W / arm
D.mkdir(parents=True, exist_ok=True)
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
CORE = ["--inner", "1", "--c1", "1", "--sv", "1", "--minseg", "--lock"]


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def rules(src, dst):
    for ext in (".kicad_pro", ".kicad_dru"):
        s = Path(src).with_suffix(ext)
        if s.exists():
            shutil.copyfile(s, Path(dst).with_suffix(ext))


res = dict(board=bid, arm=arm)
plain = W / "plain_input.kicad_pcb"
shutil.copyfile(SF / "input.kicad_pcb", plain)
rules(SF / "input.kicad_pcb", plain)
plan = W / "plan/plan.json"
if not plan.exists():
    from router.core.plan import plan_board
    t = time.time()
    pr = plan_board(plain, W / "plan", None, png=False)
    res["plan_s"] = round(time.time() - t, 1)
    res["plan_bundles"] = len(pr["bundles"])
t0 = time.time()
if arm == "A":
    r = sh(["/usr/bin/python3", "router/bundle_after.py", str(EV / "routed.kicad_pcb"), str(plain), str(plan), str(D),
            "--cross-cost", "6", "--max-cut", "8"], timeout=3000)
    res["err"] = r.stderr[-300:] if r.returncode else ""
    routed = D / "final.kicad_pcb"
    res["route_s"] = round(time.time() - t0, 1)
else:
    r = sh(["/usr/bin/python3", "router/core/trunk.py", str(plain), str(plan), str(D / "input.kicad_pcb"),
            str(D / "core.json")] + CORE, timeout=3000)
    if r.returncode:
        res["error"] = "core: " + r.stderr[-300:]
        print(json.dumps(res))
        sys.exit(1)
    res["core"] = json.loads(r.stdout.strip().splitlines()[-1])
    res["core_s"] = round(time.time() - t0, 1)
    from eval import budget
    bud = min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", bid)["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e225")
    t1 = time.time()
    if (D / "routed.kicad_pcb").exists() and "--resume" in sys.argv:
        bud = 0
    with open(D / "log.json", "w") as lo, open(D / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(D / "input.kicad_pcb"),
                            str(D / "routed.kicad_pcb"), str(int(bud)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo,
                           stderr=er) if bud else subprocess.CompletedProcess([], -1)
    res.update(budget_s=int(bud), route_s=round(time.time() - t1, 1), exit=p.returncode)
    routed = D / "routed.kicad_pcb"
res["total_s"] = round(time.time() - t0, 1)
if routed.exists():
    rules(EV / "routed.kicad_pcb", routed)
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
        str(D / "drc.json"), str(routed)], timeout=900)
    sh(["python3", "tools/autopsy.py", "board", str(routed), "--input", str(plain), "--json", str(D / "autopsy.json")],
       timeout=900)
    sh(["python3", "tools/autopsy.py", "bundles", str(plain), "--routed", str(routed), "--designer", str(DES),
        "--json", str(D / "bundles.json")], timeout=900)
    try:
        dj = json.load(open(D / "drc.json"))
        res["drc_errors"] = len(dj.get("violations", [])) + len(dj.get("unconnected_items", []))
        res["drc_viol"] = len(dj.get("violations", []))
    except Exception as e:
        res["drc_err"] = str(e)
    try:
        aj = json.load(open(D / "autopsy.json"))
        res["opens"] = aj.get("open", aj.get("opens", aj.get("n_open")))
        res["autopsy_keys"] = [k for k in aj][:8]
    except Exception as e:
        res["autopsy_err"] = str(e)
    try:
        bj = json.load(open(D / "bundles.json"))
        res.update({k: bj[k] for k in ("bundles", "ours_mm", "designer_mm", "kept_mm", "score", "ours_vias",
                                       "ours_vias_grouped", "designer_vias") if k in bj})
    except Exception as e:
        res["bundles_err"] = str(e)
(D / "run.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res)[:1500])
