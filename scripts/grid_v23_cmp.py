"""pcb-mh3e R3: compare ON rows with the stored record's fallback.after ([shorts, open, errors]); writes
runs/builder/grid-v23/r3.json and prints a summary. usage: grid_v23_cmp.py [tag_on=on]"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/grid-v23"
tag = sys.argv[1] if len(sys.argv) > 1 else "on"
conn = {}
cf = R / "runs/builder/grid-x/connections.json"
if cf.exists():
    conn = json.loads(cf.read_text())
res = []
for b in json.loads((O / "boards.json").read_text()):
    f = O / "rows" / f"{b['suite']}__{b['board']}__{tag}.json"
    if not f.exists():
        res.append({**b, "status": "NOROW"})
        continue
    r = json.loads(f.read_text())
    if r["witness"] != "pass":
        res.append({"suite": b["suite"], "board": b["board"], "status": "NOT-SCREENED", "why": f"witness {r.get('rebuilt')} vs {b['before']}"})
        continue
    on = [x["after"] for x in r["replays"] if x.get("after")]
    best = min(on) if on else None
    st = b["after"]
    status = "SAME" if best == st else ("BETTER" if best is not None and best < st else "WORSE?")
    res.append({"suite": b["suite"], "board": b["board"], "status": status, "stored_after": st, "on": on,
                "open_gain": (st[1] - best[1]) if best else None, "before": b["before"], "stopped": b.get("stopped")})
(O / "r3.json").write_text(json.dumps(res, indent=1))
from collections import Counter  # noqa: E402
c = Counter((x["suite"], x["status"]) for x in res)
print(json.dumps({f"{k[0]}:{k[1]}": v for k, v in sorted(c.items())}))
for x in res:
    if x["status"] not in ("SAME",):
        print(x["suite"][:3], x["board"][:44], x["status"], x.get("stored_after"), x.get("on"), "stopped" if x.get("stopped") else "")
