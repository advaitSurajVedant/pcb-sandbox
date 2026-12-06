"""P0 of the designer's own ExG layout (data/boards/placement/<b>/reference.kicad_pcb) with our legality check."""
import json, sys
from pathlib import Path
sys.path.insert(0, ".")
from eval import placement
V = Path("runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2")
B = "OpenHardwareExG_Shield_OpenHardwareExG_Shield"
S = V / B / "place"
ref = Path("data/boards/placement") / B / "reference.kicad_pcb"
r = placement.check(S / "input.kicad_pcb", ref, S / "fixed.json")
out = {"P0_ok": bool(r["P0_ok"]), "reasons": [str(x)[:300] for x in r["reasons"][:8]]}
Path("runs/e584/p0_designer_exg.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out)[:1500])
