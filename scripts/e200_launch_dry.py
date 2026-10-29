"""Dry check of router/escape/e200_launch.py: imports, budget lookup, ribbon stage on the real input (no router)."""
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "router/escape"))
sys.path.insert(0, str(R))
import e200_launch as L  # noqa: E402
from eval import budget  # noqa: E402

print("required", budget.for_board("dev-v2-rs2", L.BID)["required"])
w = R / "runs/builder/e200/t"
w.mkdir(exist_ok=True)
r = L.sh(["/usr/bin/python3", "router/escape/e200_ribbons.py", str(L.SF / "input.kicad_pcb"), str(w / "o.kicad_pcb"), str(w / "r.json")])
print(r.returncode, r.stdout[-100:])
