import re
p='router/e511_launch.py'; s=open(p).read()
s=s.replace('OUT = ROOT / "runs/builder/e492"','OUT = ROOT / "runs/builder/e511"')
s=s.replace('BUS_DIR = {"P": "data/trunks-e484", "O": "data/trunks-e485-F"}','BUS_DIR = {"P": "data/trunks-e484", "S": "runs/builder/e511/seed"}\nBUS_TYPE["S"] = "normal"')
s=s.replace('arms = arg("--arms", "A,P,O")','arms = arg("--arms", "A0,P0,S0,A1,P1,S1,A2,P2,S2")')
s=s.replace('jobs = int(arg("--jobs", 3))','jobs = int(arg("--jobs", 6))')
# seed-suffixed arm names
s=s.replace('def one(arm):\n    bud = budget()','def one(arm):\n    arm, seed = arm[0], arm[1:]\n    full = arm + seed\n    bud = budget()')
s=s.replace('d = OUT / arm\n    cmd','d = OUT / full\n    cmd')
s=s.replace('str(int(bud)), "0"]','str(int(bud)), seed]')
s=s.replace('if arm not in ("A", "A2"):','if arm != "A":')
s=s.replace('row = dict(arm=arm, budget_s=bud)','row = dict(arm=full, arm_kind=arm, seed=int(seed), budget_s=bud)')
s=s.replace('(d / "rows.json")','(d / "rows.json")')
open(p,'w').write(s)
