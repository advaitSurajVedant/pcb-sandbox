import os, sys, re
sys.path.insert(0, ".")
os.environ["PCB_E329"] = "1"
from pathlib import Path
from router.fr_keepout import trunk_fix
R = Path("runs/structure-freeze/dev-v2-rs2")
for n in ("Aleste-520EX_aleste", "kitspace_PSLab", "karabas-nano_karabas-nano-revB"):
    print(n, trunk_fix.plan_for(R / ("pcbench__" + n) / "input.kicad_pcb"), os.environ.get("E329_TRUNK_TYPE"))
dsn = Path("runs/builder/e329/U5/fr-work/board.dsn").read_text()
print("wires in U5 dsn:", len(re.findall(r"\(wire ", dsn)))
