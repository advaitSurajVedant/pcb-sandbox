"""E185 step 1: Router v40 on training boards at 4 Freerouting via costs, each board's own (fab-standard) rules.
Costs: default (no flag; Freerouting's 50), 25 (1/2), 12 (1/4), 100 (2x). Time: e14 = 6 s per connection, 600..14400 s.
Freerouting threads: 1 (base.THREADS). Run the whole thing pinned: taskset -c 0-7,16-23 (the Referee uses 8-15,24-31).
usage: e185_viacost.py plan [N=22] [HOURS=7] [P=12]   -> runs/builder/e185/plan.json (boards, conns, budget), projected hours
       e185_viacost.py one <board> <cost> [budget_s]   -> one run + its row (cost: default|25|12|100)
       e185_viacost.py run [P=12]                      -> every (board, cost) of the plan, foreground, resumable
Out: runs/builder/e185/work/<board>/<cost>/ and rows/<board>__<cost>.json
Row: opens, causes, partial, shorts (T1), drc (T3_all), vias, runtime_s, fr_args (what Freerouting was given)."""
import importlib.util, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("e184l", root / "scripts/e184_launch.py")
OUT = root / "runs/builder/e185"
COSTS = ["default", "25", "12", "100"]
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
DATA = Path.home() / "pcb-data/pcbench"


def e14(c):
    return int(min(14400, max(600, 6 * c)))


def _autopsy():
    s = importlib.util.spec_from_file_location("autopsy", root / "tools/autopsy.py")
    A = importlib.util.module_from_spec(s); sys.modules["autopsy"] = A; s.loader.exec_module(A)
    return A


def prep(name, cost):
    from eval import rulesets
    from router.fr_keepout import keepout
    w = OUT / "work" / name / cost
    w.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / name / "unrouted.kicad_pcb", w / "input.kicad_pcb")
    stub = w / "stub.kicad_pro"
    stub.write_text(json.dumps({"board": {"design_settings": {"rules": {}}}, "net_settings": {"classes": []}}))
    pro, dru, _ = rulesets.make(w / "input.kicad_pcb", stub, frozenset())
    (w / "input.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
    (w / "input.kicad_dru").write_text(dru)
    return w, keepout.board_minima(w / "input.kicad_pro")


def one(name, cost, budget=None):
    rowf = OUT / "rows" / f"{name}__{cost}.json"
    if rowf.exists() and "error" not in json.loads(rowf.read_text()):
        return json.loads(rowf.read_text())
    A = _autopsy()
    w, m = prep(name, cost)
    inp, rt = w / "input.kicad_pcb", w / "routed.kicad_pcb"
    c = len(A.ratsnest(A.parse_board(inp)))
    b = budget or e14(c)
    cmd = ["taskset", "-c", os.environ.get("E185_CPUS", "0-7,16-23")] if os.environ.get("E185_PIN", "1") != "0" else []
    cmd += ["uv", "run", "python", "-m", "router.fr_keepout", str(inp), str(rt), str(b), "0"] + FLAGS
    if cost != "default":
        cmd += ["--fr-via-cost", cost]
    env = dict(os.environ, PCB_STAGES="0", PCB_WITH_RULES="1")
    t0 = time.time()
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(cmd, cwd=root, env=env, stdout=lo, stderr=er)
    secs = round(time.time() - t0)
    row = {"board": name, "cost": cost, "connections": c, "budget_s": b, "exit": r.returncode, "runtime_s": secs, "minima": m}
    try:
        log = json.loads((w / "log.json").read_text())
        row["fr_args"] = (log.get("info") or log).get("extra_fr_args")
    except Exception:
        row["fr_args"] = None
    if not rt.exists():
        row["error"] = "no routed board"
    else:
        try:
            for ext in (".kicad_pro", ".kicad_dru"):   # the routed board is judged under the same rules
                shutil.copyfile(w / ("input" + ext), w / ("routed" + ext))
            res = A.autopsy(rt, inp, None, None, crossings_budget=0)
            row.update(opens=res["opens"], causes=res["classes"], vias=res["vias"], partial=res.get("live"))
            from eval import metrics
            from eval import drc, sexpr   # tiers() needs a starter board with nets; these raw boards have none: DRC pieces only
            r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
            n_err, types = metrics._error_count(r)
            shorts, _ = metrics.count_shorts(r["report"], metrics.item_nets(sexpr.parse_file(rt)))
            row.update(shorts=shorts, drc=n_err, drc_types=types)
        except Exception as e:
            row["error"] = f"score: {type(e).__name__}: {e}"[:300]
    rowf.parent.mkdir(parents=True, exist_ok=True)
    rowf.write_text(json.dumps(row, default=str))
    return row


def plan(n, H, P):
    A = _autopsy()
    sp = json.load(open(root / "runs/builder/e076/splits.json"))
    cand = []
    for name in sorted(sp["train"]):
        p = DATA / name / "unrouted.kicad_pcb"
        if not p.exists():
            continue
        try:
            c = len(A.ratsnest(A.parse_board(p)))
        except Exception:
            continue
        if 150 <= c <= 1500:
            cand.append([name, c])
    cand.sort(key=lambda r: r[1])
    if len(cand) > n:   # spread over the size range
        cand = [cand[round(i * (len(cand) - 1) / (n - 1))] for i in range(n)]
    rows = [[a, c, e14(c)] for a, c in cand]
    while rows and 4 * sum(r[2] for r in rows) / P > H * 3600:
        rows.pop()   # drop the largest
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUT / "plan.json", "w"))
    print(json.dumps({"candidates": len(cand), "boards": len(rows), "largest": rows[-1][:2] if rows else None,
                      "sum_budget_s": sum(r[2] for r in rows),
                      "projected_hours_at_P": round(4 * sum(r[2] for r in rows) / P / 3600, 2)}))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if mode == "plan":
        plan(int(sys.argv[2]) if len(sys.argv) > 2 else 22, float(sys.argv[3]) if len(sys.argv) > 3 else 7,
             int(sys.argv[4]) if len(sys.argv) > 4 else 12)
    elif mode == "one":
        r = one(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else None)
        print(json.dumps({k: r.get(k) for k in ("board", "cost", "opens", "shorts", "drc", "vias", "runtime_s", "fr_args", "error")}))
    else:
        P = int(sys.argv[2]) if len(sys.argv) > 2 else 12
        rows = json.load(open(OUT / "plan.json"))
        jobs = [(r[0], c, r[2]) for r in sorted(rows, key=lambda r: -r[2]) for c in COSTS]
        with ThreadPoolExecutor(P) as ex:
            res = list(ex.map(lambda j: one(*j), jobs))
        print(json.dumps({"done": len(res), "errors": sum(1 for x in res if "error" in x)}))
