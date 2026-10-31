import json
import glob
import collections
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "runs/builder/e262"
L = ["# E262 table (informational)", "board | cause | alone(default) | big-only | none | batch kept/laid | opens | DRC unconnected (B: zone-joined = opens-DRC)"]
tot = collections.Counter()
for f in sorted(R.glob("pcbench__*.json")):
    d = json.load(open(f))
    c = collections.Counter()
    for r in d["rows"]:
        o = "alone" if r["alone"] else ("big_only" if r.get("big") else "no_path")
        if r["alone"] and not r.get("kept"):
            o = "alone_but_batch_rejected"
        c[(r["class"], o)] += 1
        tot[(r["class"], o)] += 1
    L.append("%s | %s | laid %s kept %s | opens %d DRC %d diff %d" % (d["board"][9:40], dict(c), d.get("batch_laid"), d.get("batch_kept"), d["n_opens"], d["drc_unconnected"], d["n_opens"] - d["drc_unconnected"]))
L.append("TOTAL %s" % dict(tot))
(R / "table.md").write_text("\n".join(L) + "\n")
print("\n".join(L)[:2500])
