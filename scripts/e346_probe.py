"""E346 probe: for one board, why nets in a laid group are still not planned. python3 scripts/e346_probe.py <board>"""
import json, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]
n = sys.argv[1]
lj = json.loads((R / "runs/builder/e346/lay/work" / n / "R/lay.json").read_text().strip().splitlines()[-1])
pl = set(lj["nets"])
c = collections.Counter()
for r in lj["groups"]:
    miss = [x for x in r.get("uw_nets", []) if x not in pl]
    c[(r.get("laid"), r.get("why"), bool(r.get("net_fail")))] += len(miss)
    if miss and r.get("laid") and not r.get("net_fail"):
        print({k: v for k, v in r.items() if k not in ("uw_nets", "parts")}, len(miss), len(r["uw_nets"]))
print(dict(c))
print(lj.get("dbg_counts"))
