"""pcb-uzgx item 0c: HEAD's eval P0 check on the human placement (reference.kicad_pcb) of two boards."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import placement  # noqa: E402

out = {}
for b in ["DasBlinkinput_Das_Blinkinput", "Photodiode_dethead"]:
    d = ROOT / "runs/builder/pl" / b
    r = placement.check(str(d / "input.kicad_pcb"), str(d / "reference.kicad_pcb"), str(d / "fixed.json"))
    out[b] = {"P0_ok": r.get("P0_ok"), "reasons": [str(x)[:160] for x in r.get("reasons", [])][:3],
              "free": r.get("free"), "fixed": r.get("fixed")}
Path(ROOT / "runs/builder/pool-confirm2/item0c.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out)[:900])
