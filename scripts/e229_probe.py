import importlib.util, json, sys
from pathlib import Path
ROOT = Path(".").resolve()
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
m = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = m; spec.loader.exec_module(m)
inp = "runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb"
r = m.bundles_only(inp)
print(r["bundles"], r["wires"], list(r.keys()))
b = r["list"]
print(list(b[0].keys()))
for i, x in enumerate(b):
    print(i, len(x["nets"]), x["nets"][:3])
c = json.load(open("runs/builder/e216/p_ALL_0/core.json"))
print(c.keys())
for i, x in enumerate(c["bundles"]):
    print(i, x["nets"][:2], x["wires"], x["laid"], x["vias"], x["len_mm"])
print(json.dumps(b[2])[:700])
