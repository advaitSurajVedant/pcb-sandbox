"""E220 step 1: write plan variants with per-bundle corridors. usage: e220_plan.py k|p -> runs/builder/e220/{k,p}_{O,X0,X1}.json
O = bundle's own designer copper (per layer, via spots in both); X = corridor of another bundle of similar length (rank +1 / +2 by length)."""
import importlib.util, json, math, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
W = sys.argv[1]
E = "runs/builder/e209/pcbench__"
if W == "k":
    PJ, DES = E + "karabas-nano_karabas-nano-revB/plan.json", "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
else:
    PJ, DES = E + "P8000_WDC_Emulator_P8000_WDC_Emulator/plan.json", "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"
plan = json.load(open(PJ))
cs = plan["grid"]["cell_mm"]
d = A.parse_board(Path(DES))


def lname(i):
    return d["layers"][i] if 0 <= i < len(d["layers"]) else str(i)


byl = {}
for t in d["tracks"]:
    byl.setdefault(d["nets"][t[6]], []).append(t)
corr, plen = {}, {}
for bi, bd in enumerate(plan["bundles"]):
    if bd["plan"] is None:
        continue
    nets = set(bd["nets"])
    c = {"F.Cu": [], "B.Cu": [], "r_mm": 2 * cs}
    for net in nets:
        for t in byl.get(net, []):
            L = math.hypot(t[2] - t[0], t[3] - t[1])
            m = max(int(L / 0.5), 1)
            ln = lname(t[5])
            if ln in c:
                c[ln] += [[t[0] + (t[2] - t[0]) * q / m, t[1] + (t[3] - t[1]) * q / m] for q in range(m + 1)]
    for v in d["vias"]:
        if d["nets"][v[4]] in nets:
            c["F.Cu"].append([v[0], v[1]])
            c["B.Cu"].append([v[0], v[1]])
    corr[bi] = c
    plen[bi] = sum(len(s["cells"]) for s in bd["plan"]["stretches"])
order = sorted(corr, key=lambda b: (plen[b], b))
out = {k: json.loads(json.dumps(plan)) for k in ("O", "X0", "X1")}
nb = 0
for r, bi in enumerate(order):
    if not (corr[bi]["F.Cu"] or corr[bi]["B.Cu"]):
        continue
    nb += 1
    out["O"]["bundles"][bi]["corridor"] = corr[bi]
    for s in (0, 1):
        o = order[r + 1 + s] if r + 1 + s < len(order) else order[r - 1 - s]
        out["X%d" % s]["bundles"][bi]["corridor"] = corr[o]
Path("runs/builder/e220").mkdir(parents=True, exist_ok=True)
for k, v in out.items():
    json.dump(v, open("runs/builder/e220/%s_%s.json" % (W, k), "w"))
print(json.dumps(dict(bundles=len(plan["bundles"]), with_corridor=nb)))
