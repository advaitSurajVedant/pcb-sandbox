"""E144 corpus check: for every board with a designer copy under runs/fixtures (raw.kicad_pcb) and an unrouted copy in
pcbench, the net-level bundles (e144_bundles.find_bundles) vs. the MST order test (tools/autopsy.py), and the designer's
vias on bundle nets. Writes runs/builder/e144/bundles.json (one row per board). Run with tools/gpu-run (CPU job)."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
split = json.load(open("runs/builder/e076/splits.json"))
ok = set(split["train"]) | set(split["val"]) | set(split["test"])
root = Path.home() / "pcb-data/pcbench"
out = []
t0 = time.time()
for fx in sorted(Path("runs/fixtures").iterdir()):
    raw, inp = fx / "raw.kicad_pcb", root / fx.name / "unrouted.kicad_pcb"
    if not raw.exists() or not inp.exists():
        continue
    if fx.name not in ok:
        continue   # learning corpus only, never the eval authors' boards
    try:
        rows, seg, bi = B.find_bundles(inp)
        old = A.via_plan_only(raw, inp, raw)
        d = A.parse_board(raw)
    except Exception as e:   # noqa
        out.append({"board": fx.name, "error": str(e)[:80]})
        continue
    one = A._one_layer_nets(d) or set()
    nv = {}
    for v in d["vias"]:
        nv[d["nets"][v[4]]] = nv.get(d["nets"][v[4]], 0) + 1
    nets = {bi["nets"][i] for r in rows for i in r["items"]}
    out.append({"board": fx.name, "conns": len(seg), "size": len(seg), "old_bundles": old["bundles"], "old_conns": old["bundle_connections"],
                "new_bundles": len(rows), "new_conns": sum(r["n"] for r in rows), "new_one_layer": sum(r["one_layer"] for r in rows),
                "designer_one_layer": len(nets & one), "bundle_nets": len(nets), "designer_vias_on_bundle_nets": sum(nv.get(n, 0) for n in nets),
                "designer_vias": len(d["vias"])})
    if len(out) % 25 == 0:
        Path("runs/builder/e144/bundles.json").write_text(json.dumps(out))
Path("runs/builder/e144/bundles.json").write_text(json.dumps(out))
print(json.dumps({"boards": len(out), "s": round(time.time() - t0)}))
