import json, os, re
root = "runs/e143/e176-e161"
S = "runs/structure-freeze/dev-v2-rs2"
for b in sorted(x for x in os.listdir(root) if x.startswith("pcbench__")):
    d = f"{root}/{b}"
    L = json.load(open(f"{d}/log.json"))
    mc = (L.get("minima") or {}).get("min_clearance")
    pro = open(f"{S}/{b}/input.kicad_pro").read()
    m = re.search(r'"min_clearance":\s*([0-9.]+)', pro)
    print(b[9:30], "rules-in", os.path.exists(f"{d}/rules-in/input.kicad_dru") or os.path.exists(f"{d}/input.kicad_dru"), "log", mc, "pro", m and m.group(1))
