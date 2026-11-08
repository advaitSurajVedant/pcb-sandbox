import json, glob, os, importlib.util
R = "runs/builder/e453/c1/work"
D = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
table = {}
for arm in ("plain", "e453"):
    w = R + "/" + arm + "-karabas-nano_karabas-nano-revB"
    snaps = [("FR-handed-board", w + "/fr-work/board.kicad_pcb"),
             ("FR-input", w + "/fr-work/input.kicad_pcb"),
             ("FR-pass2-out", w + "/fr-work/p2-out-0.kicad_pcb")]
    snaps += [(os.path.basename(f)[:-10], f) for f in sorted(glob.glob(w + "/stages/*.kicad_pcb"))]
    snaps.append(("routed-final", w + "/routed.kicad_pcb"))
    table[arm] = {}
    for name, f in snaps:
        if not os.path.exists(f):
            continue
        r = A.bundles_only(w + "/input.kicad_pcb", f, D)
        t = {}
        for b in r["list"]:
            t[b["a"] + "->" + b["b"]] = [b.get("ours_mm"), b.get("ours_vias"), b.get("ours_vias_grouped"), b.get("designer_mm")]
        t["_total"] = [r.get("ours_mm"), r.get("ours_vias"), r.get("ours_vias_grouped")]
        table[arm][name] = t
json.dump(table, open("runs/builder/e454/table.json", "w"))
for arm in table:
    print(arm)
    for n, t in table[arm].items():
        print(" ", n, t["_total"], "J5U6", t.get("J5->U6"), "RN5U6", t.get("RN5->U6"))
