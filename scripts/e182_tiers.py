import sys
from eval import metrics
d = sys.argv[1] + "/"
o = metrics.tiers(d + "input.kicad_pcb", d + "routed.kicad_pcb", runtime_s=None)
print(str(o.get("detail", {}))[:500])
print({k: o[k] for k in o if k.startswith("T")}, o.get("flags"))
