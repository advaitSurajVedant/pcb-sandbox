"""E164 step 1 summary -> runs/builder/e164/s1.json. Recall = share of the board's nets with harm>0 (capped at 10 most
harmful) found in the crossing count's top-10 nets (ties by more pads)."""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
pool = json.load(open(root / "runs/builder/e164/pool.json"))
tot = 0
boards = {}
rec = []
spread = {}
for p in pool:
    f = root / "runs/builder/e164" / p["board"] / "nets.json"
    if not f.exists():
        continue
    nets = json.load(open(f))
    tot += len(nets)
    hs = sorted(((v["harm"], k) for k, v in nets.items() if v["harm"] > 0), reverse=True)
    for v in nets.values():
        spread[v["harm"]] = spread.get(v["harm"], 0) + 1
    if not hs:
        continue
    top = {k for _, k in hs[:10]}
    cr = sorted(nets, key=lambda k: (-nets[k]["cross"], -nets[k]["pads"]))[:10]
    r = len(top & set(cr)) / len(top)
    rec.append(r)
    boards[p["board"]] = {"nets": len(nets), "blockers": len(hs), "max_harm": hs[0][0], "recall10": round(r, 2)}
res = {"boards_run": len(pool), "labelled_nets": tot, "boards_with_blocker": len(boards),
       "harm_spread": dict(sorted(spread.items())), "mean_recall10": round(sum(rec) / len(rec), 3) if rec else None,
       "per_board": boards}
res["rule"] = "GO" if tot >= 1000 and len(boards) >= 20 and rec and sum(rec) / len(rec) <= 0.6 else "STOP"
json.dump(res, open(root / "runs/builder/e164/s1.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "per_board"}))
