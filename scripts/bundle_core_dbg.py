"""debug: lanes of a board near a point. usage: bundle_core_dbg.py <board_id> x y"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.bundle_core import core
from router.fr_keepout import plan_input
bid, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
lanes, st = core.plan(src, plan_input.required_path(bid))
d = plan_input.load(src, plan_input.required_path(bid))
for ln in lanes:
    if any(abs(p[0] - x) < 4 and abs(p[1] - y) < 4 for p in ln["poly"]):
        print(ln["net"], ln["layer"], ln["conn"], [(round(a, 3), round(b, 3)) for a, b in ln["poly"]], ln["width"])
for rect, ly in d["obstacles"]:
    if rect[0] - 3 < x < rect[2] + 3 and rect[1] - 3 < y < rect[3] + 3:
        print("pad", [round(v, 3) for v in rect], ly)
print(d["width"], d["clearance"], d["netcls"].get("Net-(R14-Pad2)"))
