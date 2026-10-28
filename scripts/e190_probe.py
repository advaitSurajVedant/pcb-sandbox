import sys, json
sys.path.insert(0, ".")
from eval import metrics
d = "runs/e143/e190-full-e180off/pcbench__wavegen_waveform-generator"
o = metrics.tiers(d + "/input.kicad_pcb", d + "/routed.kicad_pcb", runtime_s=None)
print({k: str(v)[:140] for k, v in o.items()})
