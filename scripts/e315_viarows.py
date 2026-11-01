"""E315: designer's Aleste via rows per bundle, with tools/autopsy.py's own rule (_via_groups: a via with another of
its bundle within 2 mm), layers per bundle from its nets' segments, each net once.
Run: uv run python scripts/e315_viarows.py   (writes runs/builder/e315/viarows.json, prints a summary)"""
import importlib.util, json
from pathlib import Path

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
INP = "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb"
DES = "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"
AUT = "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"
bi = A.parse_board(Path(INP)); d = A.parse_board(Path(DES))
found = A.find_bundles(bi, INP, A.ratsnest(bi, max_pads=5000))
a = json.load(open(AUT))
openbus = {o["net"] for o in a["list"] if o["class"] in ("via", "wires")}
by = A._segs_by_net(d)
vias = {}
for v in d["vias"]:
    vias.setdefault(d["nets"][v[4]], []).append(v)
res, seen = [], set()
for b in found:
    nets = [n for n in b["nets"] if n not in seen]   # each net once
    seen.update(nets)
    vs = [v for n in nets for v in vias.get(n, [])]
    lay = sorted({s[5] for n in nets for s in by.get(n, [])})
    res.append(dict(a=b["a"], b=b["b"], wires=b["wires"], nets=len(nets), layers=lay, vias=len(vs),
                    vias_in_rows=A._via_groups(vs), open_bus=sum(1 for n in nets if n in openbus)))
res.sort(key=lambda x: -x["open_bus"])
Path("runs/builder/e315").mkdir(parents=True, exist_ok=True)
json.dump(res, open("runs/builder/e315/viarows.json", "w"), indent=0)
t = lambda k: sum(x[k] for x in res)
print(json.dumps(dict(bundles=len(res), nets=t("nets"), vias=t("vias"), vias_in_rows=t("vias_in_rows"),
      open_bus=t("open_bus"), multi_layer=sum(1 for x in res if len(x["layers"]) > 1),
      with_rows=sum(1 for x in res if x["vias_in_rows"]))))
for x in res[:6]:
    print(x["a"], x["b"], x["wires"], x["layers"], x["vias"], x["vias_in_rows"], x["open_bus"])
