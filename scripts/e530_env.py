"""E530 step 2: compare E526 notrunk arm v Referee v70 karabas run (logs, budget). Prints <=20 lines."""
import json, re, glob
from pathlib import Path
R = Path(__file__).resolve().parents[1]
D = R / "runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB"
print("D contents", sorted(p.name for p in D.iterdir())[:8])
logs = glob.glob(str(D / "*/candidate.log"))
print("logs", logs)
pat = re.compile(r"trunk|E329|E530|budget|fixed|plan|E513|ring", re.I)
def grep(f, n=8):
    k = 0
    for ln in open(f, errors="replace"):
        if pat.search(ln):
            print("  ", ln.strip()[:170]); k += 1
            if k >= n: break
for f in logs:
    print("REF", f); grep(f)
print("E526")
grep(R / "runs/builder/e526/job/work/s0-notrunk/log.txt")
for l in open(R / "runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/results.jsonl"):
    if "karabas" in l[:400]:
        d = json.loads(l)
        print({k: v for k, v in d.items() if isinstance(v, (int, float, str)) and k in ("budget_s", "runtime_s", "seed", "opens", "board")})
