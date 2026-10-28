"""E185 step 1 read: per board, best via cost vs default, and the pre-ruled spread gate.
Gate: >= 6 boards where the best cost beats default by 2+ opens with 0 shorts and no new DRC (vs default);
and no single cost best on > 75% of those boards. Fewer than 6 -> stop (via cost is not a lever).
Best = fewest opens, then highest partial score, ties go to default. Out: runs/builder/e185/read.json."""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
out = root / "runs/builder/e185"
rows = {}
for f in sorted((out / "rows").glob("*__*.json")):
    r = json.loads(f.read_text())
    rows.setdefault(r["board"], {})[r["cost"]] = r
COSTS = ["default", "25", "12", "100"]
per, qual, incomplete = [], [], []


def key(r):
    p = r.get("partial") or {}
    return (r["opens"], -(p.get("score") or 0), COSTS.index(r["cost"]))


for b, d in sorted(rows.items()):
    ok = {c: r for c, r in d.items() if "error" not in r and r.get("opens") is not None}
    if "default" not in ok:
        incomplete.append(b)
        continue
    base = ok["default"]
    good = {c: r for c, r in ok.items() if (r.get("shorts") or 0) == 0 and (r.get("drc") or 0) <= (base.get("drc") or 0)}
    best = min(good.values(), key=key) if good else base
    gain = base["opens"] - best["opens"]
    row = {"board": b, "conns": base["connections"], "default_opens": base["opens"], "best": best["cost"], "best_opens": best["opens"],
           "gain": gain, "opens": {c: r["opens"] for c, r in ok.items()},
           "vias": {c: r["vias"] for c, r in ok.items()}, "shorts": {c: r.get("shorts") for c, r in ok.items()},
           "partial": {c: (r.get("partial") or {}).get("score") for c, r in ok.items()}, "missing": [c for c in COSTS if c not in ok]}
    per.append(row)
    if gain >= 2:
        qual.append(row)
share = {c: sum(1 for q in qual if q["best"] == c) for c in COSTS}
mx = max(share.values()) / len(qual) if qual else 0
gate = len(qual) >= 6 and mx <= 0.75
res = {"boards": len(per), "incomplete": incomplete, "qualifying": len(qual), "best_cost_counts": share,
       "max_share": round(mx, 2), "gate_pass": gate,
       "verdict": ("spread: go to the learn step" if gate else
                   "stop: via cost is not a lever (< 6 boards)" if len(qual) < 6 else
                   "stop: one cost wins nearly everywhere; a global via-cost change is next"),
       "totals_opens": {c: sum(p["opens"].get(c, 0) for p in per) for c in COSTS}}
(out / "read.json").write_text(json.dumps({"summary": res, "boards": per}, indent=1))
print(json.dumps(res))
for p in per[:14]:
    print(p["board"][:34].ljust(34), p["conns"], p["opens"], "best", p["best"])
