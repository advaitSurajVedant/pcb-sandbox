"""E246 part A / round check: tight pairs of one plan split by kind (leg-leg, leg-spine, spine-spine), table per bus pair.
usage: /usr/bin/python3 e246_partA.py <plan.json> [rows_out.txt]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.core import spine  # noqa: E402

bd = json.load(open(sys.argv[1]))["bundles"]
order = []
for k, w in enumerate(bd):
    g = w["bundle"] if w["bundle"] is not None else ("s", k)
    if g not in order:
        order.append(g)
cnt, rows = spine.plan_conflicts(bd, order)
tab = {}
for owner, kk, x, y, li, ga, gb in rows:
    key = tuple(sorted((str(ga), str(gb))))
    tab.setdefault(key, {}).setdefault(kk, 0)
    tab[key][kk] += 1
lines = ["%s | %s | %s" % (a, b, ", ".join("%s %d" % kv for kv in sorted(v.items()))) for (a, b), v in sorted(tab.items())]
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text("\n".join(lines) + "\n")
print(json.dumps(dict(by_kind=cnt, bus_pairs=len(tab), pairs_with_spine=sum(1 for v in tab.values() if set(v) - {"leg-leg"}))))
