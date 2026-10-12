import sys, json
sys.path.insert(0, ".")
from router.place import pcb_ops
b = "runs/builder/pl/rgb-strip-controller__autosave-rgb-strip/"
d = pcb_ops.dump(b + "reference.kicad_pcb", b + "fixed.json")
p = d["parts"][0]
print(list(d))
print({k: (v if k not in ("var", "pads") else "...") for k, v in p.items()})
