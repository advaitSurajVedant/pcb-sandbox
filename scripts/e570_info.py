"""E570: print own_finisher / e190 / e233 info of each stored v73 P8000 run (candidate.log json).
usage: python3 scripts/e570_info.py"""
import glob, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for r in ("t1", "t2", "t3"):
    p = glob.glob(f"{R}/runs/eval/fr-keepout@v73-e14-{r}/*/*P8000*/s0/candidate.log")[0]
    for l in open(p, errors="replace"):
        l = l.strip()
        if l.startswith("{") and '"router"' in l:
            try:
                j = json.loads(l)
            except Exception as e:
                print(r, "badjson", e)
                continue
            out[r] = {k: j.get(k) for k in ("own_finisher", "e190", "arms", "budget_s") if k in j}
            out[r]["keys"] = sorted(j)[:60]
os.makedirs(f"{R}/runs/builder/e570", exist_ok=True)
json.dump(out, open(f"{R}/runs/builder/e570/info.json", "w"), indent=1)
for r, v in out.items():
    print(r, json.dumps({k: v[k] for k in v if k != "keys"})[:500])
print(out["t1"]["keys"])
