import sys
sys.path.insert(0, ".")
from eval import metrics
w = "runs/builder/e181/read_work/e180-e180off/pcbench__kitspace_PSLab/"
o = metrics.tiers(w + "input.kicad_pcb", w + "routed.kicad_pcb", runtime_s=None)
print(o["flags"], {k: str(v)[:400] for k, v in o["detail"].items() if "err" in k.lower() or "drc" in k.lower()})
