"""E184 s2a launcher: route big train boards with Router v40 at the e14 time (6 s per connection, 600..14400 s), with a rule set, then
autopsy -> via-open labels in e167's row format. Pool of P boards; one router per board.
Boards: the train-split boards with 1000+ connections (only 3 exist: scripts/e184_pick.py) + the next largest (830..995), see CANDS.
Rules: no train board has a .kicad_pro, so the rule set is the Referee's own generator (eval/rulesets.make) on an empty project with no
designer-set keys = fab standard (track 0.15, gap 0.15, via 0.6/0.3, ring 0.13, edge 0.3), the same floor every dev-v2 board gets;
PCB_WITH_RULES=1 then finds it beside the input (router/fr_keepout/e161.with_rules).
usage: e184_launch.py plan [N=6] [HOURS=5] [P=4]   -> writes runs/builder/e184/launch_plan.json, prints name/conns/budget + projected hours
       e184_launch.py prep <board>                 -> make work dir + rule set, print the minima the router reads
       e184_launch.py one <board> [budget_s]       -> route + label one board
       e184_launch.py run [P=4]                    -> route + label every board of the plan (foreground)
Out: runs/builder/e184/work/<board>/, runs/builder/e184/rows/<board>.{jsonl,sum.json}"""
import importlib.util, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("e167", root / "scripts/e167_data.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
E.OUT = root / "runs/builder/e184"
OUT = E.OUT
PLAN = OUT / "launch_plan.json"
CANDS = [("KiCad-Library_Teensy_test_layout", 1276), ("MonApollo_analog-board", 1190), ("oskirby_logicbone", 1188),
         ("mini_mass_prog_bench_prog_rig", 995), ("perfplusplus_Ard-perf", 886), ("dorkyboard_keyboard", 830)]


def e14(c):
    return int(min(14400, max(600, 6 * c)))


def prep(name):
    from eval import rulesets
    from router.fr_keepout import keepout
    w = OUT / "work" / name
    w.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(E.DATA / name / "unrouted.kicad_pcb", w / "input.kicad_pcb")
    stub = w / "stub.kicad_pro"
    stub.write_text(json.dumps({"board": {"design_settings": {"rules": {}}}, "net_settings": {"classes": []}}))
    pro, dru, _ = rulesets.make(w / "input.kicad_pcb", stub, frozenset())
    (w / "input.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
    (w / "input.kicad_dru").write_text(dru)
    return w, keepout.board_minima(w / "input.kicad_pro")


def one(name, budget=None):
    w, m = prep(name)
    c = len(E.A.ratsnest(E.A.parse_board(w / "input.kicad_pcb")))
    b = budget or e14(c)
    env = dict(os.environ, PCB_STAGES="0", PCB_WITH_RULES="1")
    t0 = time.time()
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
                            str(b), "0"] + E.FLAGS, cwd=root, env=env, stdout=lo, stderr=er)
    s = {"budget_s": b, "used_budget_s": b, "exit": r.returncode, "route_s": round(time.time() - t0), "minima": m}
    if not (w / "routed.kicad_pcb").exists():
        return {"board": name, "error": "no routed board", **s}
    return E.make_rows(name, s)


mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
if mode == "plan":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    H = float(sys.argv[3]) if len(sys.argv) > 3 else 5
    P = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    cand = [[a, c, e14(c)] for a, c in CANDS][:n]
    while cand and sum(r[2] for r in cand) / P > H * 3600:
        cand.pop(0)   # drop the largest
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(cand, open(PLAN, "w"))
    for r in cand:
        print(r[0], r[1], r[2])
    print(json.dumps({"boards": len(cand), "sum_budget_s": sum(r[2] for r in cand),
                      "projected_hours_at_P": round(sum(r[2] for r in cand) / P / 3600, 2)}))
elif mode == "prep":
    print(json.dumps(prep(sys.argv[2])[1]))
elif mode == "one":
    print(json.dumps(one(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)))
else:
    P = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    rows = json.load(open(PLAN))
    rows.sort(key=lambda r: -r[2])
    (OUT / "rows").mkdir(exist_ok=True)
    with ThreadPoolExecutor(P) as ex:
        res = list(ex.map(lambda r: one(r[0], r[2]), rows))
    print(json.dumps({"done": len(res), "errors": sum(1 for x in res if "error" in x)}))
