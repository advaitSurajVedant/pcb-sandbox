"""E556: opens at import vs legalize: new ones, with the pad/net of the import breaks."""
import collections
import importlib.util
import json
import re

s = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
B = "runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/"
res = {}
for st in ("01-import", "02-legalize"):
    d = m.autopsy(B + "stages/" + st + ".kicad_pcb", B + "input.kicad_pcb")
    res[st] = d["list"]


def key(o):
    return (o["net"], tuple(o["a"]), tuple(o["b"]))


a = {key(o) for o in res["01-import"]}
new = [o for o in res["02-legalize"] if key(o) not in a]
print(len(res["01-import"]), len(res["02-legalize"]), "new", len(new))
rows = json.load(open("runs/builder/e556/rows.json"))
pat = re.compile(r"\[([^\]]*)\]")
brk = collections.Counter(pat.search([i for i in r[4] if "pad" not in i][0]).group(1) for r in rows)
for o in new:
    print(o["net"], o["class"], o["width"], "breaks_on_net", brk.get(o["net"], 0))
json.dump(new, open("runs/builder/e556/new_opens.json", "w"))
