"""E331 job (+ E329 arm U): via-cost search on PSLab and 120-channel, run next to the E329 Aleste arm.
(1) starts router/e329_run.py runs/builder/e329/U 9900 normal at once; (2) PSLab, 120ch x costs default|25|12|100
(Freerouting's default is 50: 25 = 1/2, 12 = 1/4, 100 = 2x; flag --fr-via-cost) x 2 reps at 25% of the e14 budget,
at most 11 processes at once -> runs/builder/e331/grid.json; (3) per board the cost with fewest mean opens; if
mean(default) - mean(pick) > the larger 2-run spread, the pick runs at the full e14 budget x 2 reps into
runs/builder/e331/full/ (else 'no pick' in picks.json); (4) waits for the E329 arm.
Run as in E328 (variant A: scored launch, no PCB_E190). Options: --check BOARD COST BUDGET (one run, no E329, no grid),
--no-e329, -j N.
Launch: tools/gpu-run e331 uv run python router/e331_job.py"""
import argparse, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board"}
COSTS = ["default", "25", "12", "100"]
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
OUT = ROOT / "runs/builder/e331"
ap = argparse.ArgumentParser()
ap.add_argument("--check", nargs=3, metavar=("BOARD", "COST", "BUDGET"))
ap.add_argument("--no-e329", action="store_true")
ap.add_argument("--pass-on", action="store_true", help="set PCB_E190=1 instead of popping it")
ap.add_argument("--full-only", help="PSLab:default,100,25;120ch:default,12,25 -> only these cells, full budget x 2 reps, runs/builder/e331/pass/")
ap.add_argument("-j", type=int, default=11)
args = ap.parse_args()


def e14(bid):
    from eval import budget as B
    return int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"])))


def one(t):
    b, c = t["board"], t["cost"]
    d = OUT / t["tag"] / b / c / str(t["rep"])
    cmd = ["uv", "run", "python", "eval/jobs/cpu_wrap.py", "uv", "run", "python", "-m", "router.fr_keepout",
           str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(t["budget_s"]), "0"] + FLAGS
    if c != "default":
        cmd += ["--fr-via-cost", c]
    env = dict(os.environ, PCB_STAGES="1")
    if args.pass_on:
        env["PCB_E190"] = "1"
    else:
        env.pop("PCB_E190", None)
    env.pop("PCB_WITH_RULES", None)
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BOARDS[b] / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    r = dict(t, exit=p.returncode, route_s=round(time.time() - t0, 1), cmd=" ".join(cmd[-4:] if c == "default" else cmd[-2:]))
    try:
        r["fr_args"] = (lambda l: (l.get("info") or l).get("extra_fr_args"))(json.loads((d / "log.json").read_text()))
    except Exception:
        pass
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
            r["vias"] = ap_.get("vias")
            r["shorts"] = ap_.get("shorts")
        except Exception as ex:
            r["read_err"] = str(ex)
    (d / "run.json").write_text(json.dumps(r))
    return r


if args.check:
    b, c, bud = args.check
    r = one(dict(tag="check", board=b, cost=c, rep=1, budget_s=int(bud)))
    print(json.dumps(r)[:1500])
    sys.exit(0)

if args.full_only:
    full = {b: e14(BOARDS[b]) for b in BOARDS}
    ft = []
    for part in args.full_only.split(";"):
        b, cs = part.split(":")
        ft += [dict(tag="pass", board=b, cost=c, rep=r, budget_s=full[b]) for c in cs.split(",") for r in (1, 2)]
    with ThreadPoolExecutor(args.j) as ex:
        fres = list(ex.map(one, ft))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pass.json").write_text(json.dumps(fres, indent=1))
    print("done", flush=True)
    sys.exit(0)

e329 = None
if not args.no_e329:
    e329 = subprocess.Popen(["uv", "run", "python", "router/e329_run.py", "runs/builder/e329/U", "9900", "normal"], cwd=ROOT)
full = {b: e14(BOARDS[b]) for b in BOARDS}
tasks = [dict(tag="grid", board=b, cost=c, rep=r, budget_s=int(round(full[b] * 0.25)), full_s=full[b])
         for b in BOARDS for c in COSTS for r in (1, 2)]
tasks.sort(key=lambda t: -t["budget_s"])
print(f"grid runs={len(tasks)} procs<={args.j} full={full}", flush=True)
with ThreadPoolExecutor(args.j) as ex:
    grid = list(ex.map(one, tasks))
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "grid.json").write_text(json.dumps(grid, indent=1))
picks, ft = {}, []
for b in BOARDS:
    m = {}
    for c in COSTS:
        o = [g["opens"] for g in grid if g["board"] == b and g["cost"] == c and g.get("opens") is not None]
        if o:
            m[c] = (sum(o) / len(o), max(o) - min(o))
    if "default" not in m:
        picks[b] = "no pick (no default result)"
        continue
    best = min(m, key=lambda c: m[c][0])
    spread = max(s for _, s in m.values())
    if best != "default" and m["default"][0] - m[best][0] > spread:
        picks[b] = dict(cost=best, gain=m["default"][0] - m[best][0], spread=spread, means={k: v[0] for k, v in m.items()})
        ft += [dict(tag="full", board=b, cost=best, rep=r, budget_s=full[b]) for r in (1, 2)]
    else:
        picks[b] = "no pick"
(OUT / "picks.json").write_text(json.dumps(picks, indent=1))
print(json.dumps(picks), flush=True)
fres = []
if ft:
    with ThreadPoolExecutor(len(ft)) as ex:
        fres = list(ex.map(one, ft))
(OUT / "full.json").write_text(json.dumps(fres, indent=1))
if e329:
    e329.wait()
print("done", flush=True)
