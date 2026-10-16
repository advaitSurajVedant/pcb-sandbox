import sys; sys.path.insert(0, ".")
from eval import metrics
d = "runs/eval/fr-keepout@v30-e9-r1/dev-v2-rs/pcbench__mppt-2420-hc_mppt-2420-hc/s0/"
t = metrics.tiers(d + "input.kicad_pcb", d + "routed.kicad_pcb")
print({k: (v if k != "detail" else list(v)[:8]) for k, v in t.items()})
