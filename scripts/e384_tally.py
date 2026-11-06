"""E384: tally lost designer side-by-side mm by plan choice. Informational. Prints <=20 lines."""
import importlib.util, json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("autopsy", root / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = A; sp.loader.exec_module(A)
e373 = json.load(open(root / "runs/builder/e373/summary.json"))["per_board"]
out = {}
for bn in ["Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB", "P8000_WDC_Emulator_P8000_WDC_Emulator", "kitspace_PSLab"]:
    k = "pcbench__" + bn
    d = root / "runs/eval/fr-keepout@v61-e14-c3/dev-v2-rs2" / k / "s0"
    e = e373.get(k, {})
    if e.get("has_plan"):
        c = e["classes"]
        out[bn] = {"designer": e["designer_mm"], "ours": e["final_mm"], "no_trunk": c["no-trunk"],
                   "lay_short": c["lay-failed"], "FR": c["FR-ripped"] + c["FR-moved"], "src": "E373"}
        continue
    ref = A._designer(root, k)
    r = A.bundles_only(d / "input.kicad_pcb", d / "routed.kicad_pcb", ref if ref.exists() else None)
    out[bn] = {"keys": [x for x in r if x != "list"]}
    for x in r:
        if isinstance(r[x], (int, float)):
            out[bn][x] = r[x]
(root / "runs/builder/e384").mkdir(parents=True, exist_ok=True)
json.dump(out, open(root / "runs/builder/e384/raw.json", "w"), indent=1)
print(json.dumps(out)[:1800])
