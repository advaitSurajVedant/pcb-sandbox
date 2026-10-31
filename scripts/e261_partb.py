import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e255_split as e5
ap = e5.ap
d = ROOT / "runs/builder/e258/srambo_1_srambo_1"
plan = json.loads((d / "plan.json").read_text())["plan"]
sn = {n for p in plan for n in p["nets"]}
b = ap.parse_board(str(d / "final.kicad_pcb"))
op = [b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)]
print(json.dumps({"opens": len(op), "standin_nets": sorted(sn), "open_nets": [(n, n in sn) for n in op]}))
