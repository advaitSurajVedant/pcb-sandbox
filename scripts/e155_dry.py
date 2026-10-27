"""E155 step 2 dry (a): the pick on all inputs; (b)/(c) are short runs via router/e143_launch.py arm e155."""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from router.fr_keepout import e155_pick
cases = json.load(open(root / "runs/builder/e155/cases.json"))
plan = sorted(c["id"].replace("pcbench__", "") for c in cases if e155_pick.is_plan_board(c["input"]))
print(len(cases), plan)
json.dump({"n": len(cases), "plan_boards": plan}, open(root / "runs/builder/e155/s2_pick.json", "w"), indent=1)
