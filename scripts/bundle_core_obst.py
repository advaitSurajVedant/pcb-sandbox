"""usage (python3 with repo on path): scripts/bundle_core_obst.py <board.kicad_pcb> x y r: plan_input obstacles near (x, y)."""
import sys
sys.path.insert(0, ".")
from router.fr_keepout import plan_input  # noqa: E402

d = plan_input.load(sys.argv[1])
x, y, r = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
for rect, ly in d["obstacles"]:
    if rect[2] > x - r and rect[0] < x + r and rect[3] > y - r and rect[1] < y + r:
        print([round(v, 3) for v in rect], ly)
print(d["width"], d["clearance"], d.get("netcls", {}).get("GND"))
