"""pcb-kpn step 1: list unconnected items of a routed board (informational). Usage: kpn_unconn.py routed input"""
import json
import sys
from pathlib import Path

from eval import drc, metrics

p, inp = Path(sys.argv[1]), Path(sys.argv[2])
r = drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
rep = r["report"]
out = {"errors": r["errors"], "shorts": r["shorts"], "unconnected": []}
for u in rep.get("unconnected_items") or []:
    out["unconnected"].append([(i.get("description"), i.get("pos")) for i in u.get("items", [])])
print(json.dumps(out)[:3000])
