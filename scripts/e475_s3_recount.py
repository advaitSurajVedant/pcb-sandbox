"""E475 s3: per-bundle-id side by side on the s2 plan board. usage: python3 scripts/e475_s3_recount.py"""
import json, sys, importlib.util
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
B = "runs/structure-freeze/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/"
r = ap.bundles_only(B + "input.kicad_pcb", "runs/builder/e475/s2/plan_board.kicad_pcb", B + "reference.kicad_pcb")
want = ({"J5", "RN5"}, {"RN5", "U6"})
rows = [x for x in r["list"] if {x["a"], x["b"]} in want]
print(len(rows), sorted(rows[0].keys()) if rows else "none")
for x in rows:
    print({k: x[k] for k in x if k in ("id", "a", "b", "nets", "n", "ours_mm", "designer_mm", "des_mm")})
json.dump(rows, open("runs/builder/e475/s3_recount.json", "w"), indent=1, default=str)
