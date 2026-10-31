"""E253 bundle totals: V, H, S, graft-only input. One line per arm; details in runs/builder/e253/bundles_<arm>.json."""
import json
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
E = "runs/builder/e253"
inp = E + "/v/input.kicad_pcb"
arms = {
    "V": "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/s0/routed.kicad_pcb",
    "graft": E + "/fix/input.kicad_pcb",
    "H": E + "/fix/out.kicad_pcb",
    "S": E + "/free/out.kicad_pcb",
}
for k, p in arms.items():
    if not (R / p).exists():
        print(k, "missing")
        continue
    j = E + "/bundles_" + k + ".json"
    subprocess.run(["python3", "tools/autopsy.py", "bundles", inp, "--routed", p, "--json", j],
                   cwd=R, capture_output=True)
    b = json.load(open(R / j))
    print(k, b.get("ours_mm"), "vias", b.get("ours_vias"), "rows", b.get("ours_vias_grouped"))
