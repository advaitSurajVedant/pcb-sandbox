"""E248: run the full plan check on an existing plan. usage: e248_check.py <dir with plain_input + plan/plan.json> [listN]  (/usr/bin/python3)"""
import collections
import json
import os
import sys
from pathlib import Path

os.environ["PCB_E248"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.core import spine as SP  # noqa: E402

d = Path(sys.argv[1])
bd = json.loads((d / "plan/plan.json").read_text())["bundles"]
SP.load_padinfo(d / "plain_input.kicad_pcb")
order = []
for w in bd:
    g = w["bundle"] if w["bundle"] is not None else ("s", bd.index(w))
    if g not in order:
        order.append(g)
cnt, rows = SP.plan_conflicts(bd, order)
print(json.dumps(cnt))
by = collections.Counter((r[1], r[0] is not None) for r in rows)
print({"%s/%s" % k: v for k, v in by.items()})
for r in [r for r in rows if r[1].startswith("same:")][: int(sys.argv[2]) if len(sys.argv) > 2 else 0]:
    print([round(x, 2) if isinstance(x, float) else x for x in r])
(d / "e248_rows.json").write_text(json.dumps(rows, default=str))
