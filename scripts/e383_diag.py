import sys, json, collections
sys.path.insert(0, "router/fr_keepout")
import via_row as V
R = "runs/structure-freeze/dev-v2-rs2/"
for n, b in (("karabas", "pcbench__karabas-nano_karabas-nano-revB"), ("p8000", "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"), ("aleste", "pcbench__Aleste-520EX_aleste")):
    info = V.plan_buses(R + b + "/input.kicad_pcb")[0]
    c = collections.Counter(r.get("why_kind") or r["why"][:30] for r in info)
    print(n, json.dumps(V.summary(info)), dict(c))
