"""E465 s2: per-set table, both units, both sides. Autopsy bundle unit (first-seen set, as E463) and count-once (each net's length once, in
the first set it appears in). Designer count-once = the bundle's designer_mm split evenly over its nets (per-wire lengths are not in the list)."""
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
STORE = sys.argv[1] if len(sys.argv) > 1 else "runs/builder/e465/lay.kicad_pcb"
r = ap.bundles_only(R + "input.kicad_pcb", STORE, "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
SETS = [("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")]
print(list(r["list"][0].keys()))
seen = {}
for x in r["list"]:
    k = (x["a"], x["b"])
    if k in SETS and k not in seen:
        seen[k] = x
rows = []
for k, x in seen.items():
    rows.append(dict(set="%s-%s" % k, ours_unit=x["ours_mm"], designer_unit=x["designer_mm"]))
json.dump(rows, open("runs/builder/e465/once_raw.json", "w"), indent=1)
print(rows)
claimed = set(); tab = []
tot_o = tot_d = tu_o = tu_d = 0
for k, x in seen.items():
    nets = list(x["nets"]); new = [n for n in nets if n not in claimed]; claimed |= set(nets)
    f = len(new) / max(len(nets), 1)
    tab.append("%-7s nets %d new %d | unit ours %6.1f des %6.1f | once ours %6.1f des %6.1f" % ("%s-%s" % k, len(nets), len(new), x["ours_mm"], x["designer_mm"], x["ours_mm"] * f, x["designer_mm"] * f))
    tu_o += x["ours_mm"]; tu_d += x["designer_mm"]; tot_o += x["ours_mm"] * f; tot_d += x["designer_mm"] * f
tab.append("TOTAL unit ours %.1f des %.1f | once ours %.1f des %.1f" % (tu_o, tu_d, tot_o, tot_d))
open("runs/builder/e465/once_table.txt", "w").write("\n".join(tab) + "\n")
print("\n".join(tab))
