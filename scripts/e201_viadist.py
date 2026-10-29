import importlib.util, json, sys
from collections import Counter
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); au = importlib.util.module_from_spec(sp); sp.loader.exec_module(au)
w = "runs/builder/e201/step1/"
b = au.parse_board(w + "bundles.kicad_pcb")
g = json.load(open(w + "groups.json"))
gs = [x for r in g["rows"] for x in r["groups"] if x.get("laid")]
vias = Counter(b["nets"][v[4]] for v in b["vias"])
pads = Counter(b["nets"][p[7]] for p in b["pads"] if len(p) > 7)
nv = [vias[n] for x in gs for n in x["nets"]]
print("nets", len(nv), "zero-via", sum(1 for v in nv if v == 0), "<=1 via", sum(1 for v in nv if v <= 1), "<=2", sum(1 for v in nv if v <= 2))
print("pads per net", sorted(Counter(pads[n] for x in gs for n in x["nets"]).items()))
print("groups with all nets <=1 via", sum(1 for x in gs if all(vias[n] <= 1 for n in x["nets"])), "<=2", sum(1 for x in gs if all(vias[n] <= 2 for n in x["nets"])))
two = [n for x in gs for n in x["nets"] if pads[n] == 2]
print("2-pad nets", len(two), "zero-via", sum(1 for n in two if vias[n] == 0))
