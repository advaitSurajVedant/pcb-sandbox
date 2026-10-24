"""E066 step2: re-solve the stored opens at a finer grid. /usr/bin/python3 scripts/e066_fine.py <board> <scale> <min>"""
import json, sys, re
sys.path.insert(0, ".")
from pathlib import Path
from router.bundle_finish.blocked import Model

raw = json.load(open("runs/builder/e066/part0_raw.json"))
row = [r for r in raw if sys.argv[1] in r["board"] and r["run"] == 1][0]
path = row["routed"].replace("/runs/wt/e11-v40-r1/", "/")
rep = json.load(open("runs/builder/e066/" + row["board"][:30] + "/drc.json"))
B = re.compile(r"\[([^\]]*)\]")
conns = []
for v in rep.get("unconnected_items") or []:
    its = v.get("items") or []
    if len(its) == 2:
        n = [m.group(1) for m in (B.search(i.get("description") or "") for i in its) if m]
        if n:
            conns.append((n[0], [(i["pos"]["x"], i["pos"]["y"]) for i in its]))
m = Model(path, float(sys.argv[2]), float(sys.argv[3]))
print(row["board"][:25], "cell", round(m.cell, 3), "grid", m.nx, m.ny, "w/c", m.w, m.c)
for net, (a, b) in conns[:int(sys.argv[4]) if len(sys.argv) > 4 else 3]:
    r = m.solve(net, a, b, 1500000)
    print(net, r)
