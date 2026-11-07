import json, glob, os
rows = []
for f in sorted(glob.glob("runs/builder/e403/*.json")):
    d = json.load(open(f))
    k = d["board"].replace("pcbench__", "")
    plan = {"Aleste-520EX_aleste": 1968, "karabas-nano_karabas-nano-revB": 139}.get(k, 0)
    rows.append((k, d["bundles"], d["wires"], plan, d.get("laid_wires", 0), d.get("mm", 0), d.get("secs", 0)))
rows.sort(key=lambda r: -r[4])
out = ["| board | bundles | bundle wires | trunk segs stored today | wires layable pad-clear | mm | s |", "|---|---|---|---|---|---|---|"]
for r in rows:
    out.append("| %s | %d | %d | %d | %d | %.0f | %s |" % r)
open("runs/builder/e403/table.md", "w").write("\n".join(out))
print(len(rows), sum(r[1] for r in rows), sum(r[2] for r in rows), sum(r[4] for r in rows), sum(1 for r in rows if r[4] == 0 and r[1]))
for r in rows[:14]:
    print(r)
for r in rows:
    if any(s in r[0] for s in ("P8000", "PSLab", "120-channel")):
        print(r)
