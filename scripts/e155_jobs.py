import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import budget
d = json.load(open(root / "runs/builder/e155/s2_pick.json"))
jobs = [["e155", n] for n in d["plan_boards"]]
json.dump(jobs, open(root / "runs/builder/e155/jobs.json", "w"))
bud = {n: int(budget.for_board("dev-v2-rs2", "pcbench__" + n)["route_s"]) for n in d["plan_boards"]}
json.dump({"pick_all56": d["plan_boards"], "budgets_s": bud,
           "dry_74Logic_plan": "pick plan (14.8), e136+e140 K15 ran, Freerouting wrote board at 90 s",
           "dry_ponchoedu_v40": "pick v40 (72.8), wrote board at 90 s, unchanged path",
           "launch": "PCB_E155=1 via router/e143_launch.py --jobs runs/builder/e155/jobs.json 2 (arm e155)"},
          open(root / "runs/builder/e155/s2_dry.json", "w"), indent=1)
print(bud)
