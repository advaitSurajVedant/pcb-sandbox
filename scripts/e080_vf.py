import sys; sys.path.insert(0, ".")
import json, sys
from router.plan import via_free
b = sys.argv[1]
print(json.dumps(via_free.run(f"data/boards/{b}/input.kicad_pcb", f"runs/e080/{b}/vf", 120, f"runs/e080/{b}/vf_info.json")))
