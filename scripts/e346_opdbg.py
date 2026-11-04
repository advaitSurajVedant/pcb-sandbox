import os, sys, runpy, json
os.environ["E346_ARM"] = "P2"; os.environ["E346_OPDBG"] = "1"
f = "runs/builder/e346/otherpair_P2.jsonl"
if os.path.exists(f):
    os.remove(f)
sys.argv = ["e346_split_dbg.py"]
runpy.run_path("scripts/e346_split_dbg.py", run_name="__main__")
r = [json.loads(l) for l in open(f)]
r.sort(key=lambda x: -x["other_pair_mm"])
print(len(r), "nets; other_pair mm", round(sum(x["other_pair_mm"] for x in r)), "of which on pairs the lay did lay", round(sum(x["other_laid_mm"] for x in r)))
for x in r[:6]:
    print({k: (round(v) if isinstance(v, float) else v) for k, v in x.items()})
