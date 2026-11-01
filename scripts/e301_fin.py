"""E301 step 1: own-finisher v2 rounds (1-4) on a lane board. Usage: e301_fin.py <board-name>"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.finish import own_finisher as of  # noqa: E402

b = sys.argv[1]
src = ROOT / "runs/builder/e299b" / b
out = ROOT / "runs/builder/e301" / b
out.mkdir(parents=True, exist_ok=True)
info = of.finish(src / "routed.kicad_pcb", src / "input.kicad_pcb", out, rounds=3, budget_s=900, r4=True)
(out / "info.json").write_text(json.dumps(info))
print(json.dumps(info))
