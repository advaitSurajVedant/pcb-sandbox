"""E144: corrected bundles on a board and what the designer did with them. usage: e144_measure.py <board name>"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
name = sys.argv[1]
inp = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
raw = Path("runs/fixtures") / name / "raw.kicad_pcb"
rows, seg, bi = B.find_bundles(inp)
d = A.parse_board(raw)
one = A._one_layer_nets(d) or set()
nvia = {}
for v in d["vias"]:
    nvia[d["nets"][v[4]]] = nvia.get(d["nets"][v[4]], 0) + 1
out = {"board": name, "bundles": len(rows), "conns_in_bundles": sum(r["n"] for r in rows),
       "one_layer_by_order": sum(r["one_layer"] for r in rows), "rows": []}
des_one = des_via = 0
for r in rows:
    nm = [bi["nets"][i] for i in r["items"]]
    r["designer_one_layer"] = sum(1 for n in nm if n in one)
    r["designer_vias_on_nets"] = sum(nvia.get(n, 0) for n in set(nm))
    des_one += r["designer_one_layer"]
    des_via += r["designer_vias_on_nets"]
    out["rows"].append({k: r[k] for k in ("a", "b", "n", "one_layer", "crossers", "through", "designer_one_layer", "designer_vias_on_nets")})
out["designer_one_layer"] = des_one
out["designer_vias_on_bundle_nets"] = des_via
Path(f"runs/builder/e144/bundles-{name}.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "rows"}))
for r in out["rows"][:10]:
    print(r)
