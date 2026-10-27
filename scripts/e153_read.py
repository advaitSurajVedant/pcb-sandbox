"""E153 read: per board DRC (rules from input, scorer severity policy) and partial opens. Prints <=20 lines."""
import json, subprocess, sys, os
sys.path.insert(0, ".")
from eval import drc, metrics

root = sys.argv[1] if len(sys.argv) > 1 else "runs/e143/e148"
boards = [b for b in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, b))]
res = {}
for b in boards:
    d = os.path.join(root, b)
    r = os.path.join(d, "routed.kicad_pcb")
    i = os.path.join(d, "input.kicad_pcb")
    if not os.path.exists(r):
        res[b] = "no routed"
        continue
    try:
        s = drc.run(r, rules_from=i, severity_overrides=metrics.POLICY)
    except Exception as e:
        s = {"err": str(e)[:80]}
    p = subprocess.run(["python3", "tools/autopsy.py", "partial", r, "--input", i], capture_output=True, text=True)
    try:
        pj = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        pj = {"raw": p.stdout[:100]}
    res[b] = {"drc": {k: v for k, v in s.items() if k != "report"}, "partial": pj}
os.makedirs("runs/builder/e153", exist_ok=True)
json.dump(res, open("runs/builder/e153/s3.json", "w"), indent=1, default=str)
for b, v in res.items():
    print(b[:30], str(v)[:200])
