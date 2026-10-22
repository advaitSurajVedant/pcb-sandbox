import sys
sys.path.insert(0, ".")
from eval import integrity
d = "runs/builder/pcb-bcw0/step5/pcbench__mppt-2420-hc_mppt-2420-hc/"
r = integrity.compare(d + "input.kicad_pcb", d + "base.kicad_pcb")
print(r["ok"], r["n_diffs"], r["diffs"][:3])
