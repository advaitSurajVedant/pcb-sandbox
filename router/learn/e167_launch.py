"""E167 launcher: train boards with 150..1500 connections, drop smallest until sum(e13 budget)/P <= H hours, run P at once.
usage: e167_launch.py plan|run [P=16] [H=5]"""
import json, subprocess, sys, importlib.util
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("e167", root / "scripts/e167_data.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
from eval import budget
A = E.A
mode = sys.argv[1]
P = int(sys.argv[2]) if len(sys.argv) > 2 else 16
H = float(sys.argv[3]) if len(sys.argv) > 3 else 5
out = E.OUT
out.mkdir(parents=True, exist_ok=True)
plan = out / "launch_plan.json"
if mode == "plan":
    rows = []
    for name in E.train_boards():
        p = E.DATA / name / "unrouted.kicad_pcb"
        if not p.exists():
            continue
        try:
            c = len(A.ratsnest(A.parse_board(p)))
            if 150 <= c <= 1500:
                rows.append((name, c, int(budget.for_input(p)["route_s"])))
        except Exception:
            continue
    rows.sort(key=lambda r: r[1])
    while rows and sum(r[2] for r in rows) / P > H * 3600:
        rows.pop(0)
    json.dump(rows, open(plan, "w"))
    s = sum(r[2] for r in rows)
    print(json.dumps({"boards": len(rows), "sum_budget_s": s, "hours_at_P": round(s / P / 3600, 2)}))
else:
    rows = json.load(open(plan))
    rows.sort(key=lambda r: -r[2])
    (out / "rows").mkdir(exist_ok=True)

    def go(r):
        with open(out / f"rows/{r[0]}.out", "w") as f:
            return subprocess.run(["uv", "run", "python", "scripts/e167_data.py", "run", r[0]], cwd=root, stdout=f, stderr=subprocess.STDOUT).returncode
    with ThreadPoolExecutor(P) as ex:
        res = list(ex.map(go, rows))
    print(json.dumps({"done": len(res), "nonzero": sum(1 for x in res if x)}))
