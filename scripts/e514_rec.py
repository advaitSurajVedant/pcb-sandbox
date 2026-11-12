"""E514: per-run record of Aleste runs: budget, route_s, stage seconds, opens, runs at once. Prints a compact table."""
import json, sys, glob, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]


def last_json(p):
    out = []
    for ln in open(p, errors="replace"):
        ln = ln.strip()
        if ln.startswith("{"):
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
    return out


for c in (1, 2, 3):
    f = R / f"runs/eval/fr-keepout@v63-e14-c{c}/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/candidate.log"
    js = last_json(f)
    print("v63 c%d" % c, len(js), "json lines")
    for j in js[-1:]:
        print(" keys", list(j)[:30])
        for k in ("budget_s", "route_s", "fr_s", "stopped", "after"):
            if k in j:
                print(" ", k, str(j[k])[:100])
    cp = f.parent / "cpu.json"
    if cp.exists():
        print(" cpu", cp.read_text()[:300])
for arm in ("A0", "A1", "A2", "P0", "S0"):
    p = R / "runs/builder/e511" / arm / "rows.json"
    if p.exists():
        d = json.load(open(p))
        rows = d if isinstance(d, list) else d.get("rows", [d])
        for r in rows[:1]:
            print(arm, {k: (v if not isinstance(v, (dict, list)) else "...") for k, v in r.items()})
