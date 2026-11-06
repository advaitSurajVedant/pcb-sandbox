import sys, json, glob
sys.path.insert(0, "router/fr_keepout")
import via_row as V
R = "runs/structure-freeze/dev-v2-rs2/"
rows = []
for d in sorted(glob.glob(R + "*/input.kicad_pcb")):
    n = d.split("/")[-2].replace("pcbench__", "")
    try:
        info = V.plan_buses(d)[0]
        rows.append((n, V.summary(info)))
    except Exception as e:
        rows.append((n, {"err": str(e)[:60]}))
with open("runs/builder/e383/count_all.json", "w") as f:
    json.dump(rows, f)
print(len(rows))
for n, s in rows:
    if s.get("err") or s.get("vias"):
        print(n[:40], json.dumps(s)[:100])
