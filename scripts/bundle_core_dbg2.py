"""debug: nets of pads near a point + conns ending near it. usage: bundle_core_dbg2.py <board_id> x y"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew
from router.fr_keepout import plan_input
bid, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
b = pcbnew.LoadBoard(str(src))
for fp in b.GetFootprints():
    for pd in fp.Pads():
        p = pd.GetPosition()
        if abs(p.x / 1e6 - x) < 3 and abs(p.y / 1e6 - y) < 3:
            print(fp.GetReference(), pd.GetNumber(), pd.GetNetname(), p.x / 1e6, p.y / 1e6, pd.GetAttribute())
d = plan_input.load(src, plan_input.required_path(bid))
for c in d["conns"]:
    for q in (c["a"], c["b"]):
        if abs(q[0] - x) < 0.5 and abs(q[1] - y) < 0.5:
            print(c)
