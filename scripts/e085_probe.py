import sys
sys.path.insert(0, ".")
from eval import metrics
b = "runs/eval/fr-keepout@v34-e9-r3/dev-v2-rs/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/s0/"
o = metrics.tiers(b + "input.kicad_pcb", b + "routed.kicad_pcb")
d = o.get("detail") or {}
print({k: v for k, v in o.items() if k != "detail"})
print(d.get("error"), d.get("error_types"))
