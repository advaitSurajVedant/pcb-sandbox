"""E498 s2: 120-channel, ONE job, 3 arms (same job, same budget). A = plain v65, no seed. D = the designer's own copper
(his layer, wires and via spots) of the 60 capacitor-row links as PROTECTED seed. R = our rule: all 60 links on B.Cu, a via
at each end (in the pad when it fits; lanes 0/+0.7/-0.7 mm for overlapping links of a row, vias beside the pad with an F.Cu stub),
as PROTECTED seed. Protect = Freerouting keeps and outputs them, others route around. Nothing is fixed.
Plans are built by scripts/e498_mkplan.py (run with /usr/bin/python3, needs pcbnew) into runs/builder/e498/plan/{D,R}.json.
Launch (bare): tools/gpu-run e498 uv run python router/e498_launch.py     Dry: --dry (writes runs/builder/e498/s2_dry.json)
Rows: runs/builder/e498/<arm>/rows.json (opens, classes, vias, open nets, seconds). Via size: our 0.762/0.4 for R; D uses his."""
import json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0"
OUT = ROOT / "runs/builder/e498"
PLAN = OUT / "plan"
BUDGET = 1454.0   # what v65 ran with on this board
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ARMS = ["A", "D", "R"]
dry = "--dry" in sys.argv


def arm_env(arm):
    env = dict(os.environ, PCB_STAGES="1")
    for k in ("E322_TRUNKS", "E329_TRUNK_TYPE", "E477_MIXED", "E329_PLAN_DIR", "PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464", "E487_LOCK_BUS"):
        env.pop(k, None)
    if arm in ("D", "R"):
        pf = PLAN / (arm + ".json")
        d = OUT / "planrun" / arm   # one plan folder per arm: E329_PLAN_DIR must not see the other arm's file
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy(pf, d / (arm + ".json"))
        env.update(E329_PLAN_DIR=str(d), E322_TRUNKS=str(d / (arm + ".json")), E329_TRUNK_TYPE="normal", E477_MIXED="1")
    return env


def one(arm):
    d = OUT / arm
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout.v65", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(int(BUDGET)), "0"] + FLAGS
    env = arm_env(arm)
    row = dict(arm=arm, budget_s=BUDGET, env={k: env.get(k) for k in sorted(env) if k.startswith(("E3", "E4", "PCB_"))})
    if dry:
        return row
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SRC / ("input" + ext)).exists():
            shutil.copy(SRC / ("input" + ext), d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    row.update(exit=p.returncode, route_s=round(time.time() - t0, 1))
    row.update(score(d / "routed.kicad_pcb", d / "input.kicad_pcb", d))
    (d / "rows.json").write_text(json.dumps(row, indent=1))
    return row


def score(fin, inp, d):
    out = {}
    try:
        if fin.exists():
            a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(fin), "--input", str(inp)], cwd=ROOT, capture_output=True, text=True)
            (d / "autopsy.json").write_text(a.stdout)
            r = json.JSONDecoder().raw_decode(a.stdout)[0]
            out.update(opens=r.get("opens"), classes=r.get("classes"), vias_total=r.get("vias", {}).get("ours"),
                       open_nets=sorted({o["net"] for o in r.get("list", [])}))
    except Exception as e:
        out["score_err"] = str(e)[:120]
    return out


def dry_run():
    from router.fr_keepout import trunk_fix
    text = (SRC / "fr-work/board.dsn").read_text()
    res_all = {}
    for arm in ARMS:
        row = one(arm)
        r = dict(env={k: v for k, v in row["env"].items() if k.startswith(("E3", "E4"))})
        if arm == "A":
            r.update(plan_wires=0, plan_vias=0, protect=0, fixed=text.count("(type fix"))
        else:
            kept = json.load(open(PLAN / (arm + ".json")))
            old = os.environ.get("E329_TRUNK_TYPE")
            os.environ["E329_TRUNK_TYPE"] = "normal"
            res, info = trunk_fix.apply(text, kept)
            if old is None:
                os.environ.pop("E329_TRUNK_TYPE")
            r.update(plan_wires=len(kept["segments"]), plan_vias=len(kept["vias"]), apply_info=info,
                     dsn_via_lines_added=len(re.findall(r"^\s*\(via ", res, re.M)) - len(re.findall(r"^\s*\(via ", text, re.M)),
                     protect=res.count("(type protect") - text.count("(type protect"), fixed=res.count("(type fix") - text.count("(type fix"),
                     via_dia_set=sorted({(v["dia"], v["drill"]) for v in kept["vias"]}))
        res_all[arm] = r
    res_all["score_branch_on_v65_board"] = {k: v for k, v in score(SRC / "routed.kicad_pcb", SRC / "input.kicad_pcb", OUT).items() if k != "open_nets"}
    (OUT / "s2_dry.json").write_text(json.dumps(res_all, indent=1))
    print(json.dumps(res_all)[:1800])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if dry:
        dry_run()
        sys.exit(0)
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, ARMS))
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:3000])
