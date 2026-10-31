"""E252 step 1: finisher rounds on one v40 e14-c2 board. Usage: e252_step1.py <board-stem> <outdir> [budget_s]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from router.finish import own_finisher as OF  # noqa: E402

ED = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
stem, out = sys.argv[1], Path(sys.argv[2])
ev = ED / stem / "s0"
info = OF.finish(ev / "routed.kicad_pcb", ev / "fr-work/input.kicad_pcb", out, 3,
                 float(sys.argv[3]) if len(sys.argv) > 3 else 560)
info["board"] = stem
out.mkdir(parents=True, exist_ok=True)
(out / "res.json").write_text(json.dumps(info))
print(json.dumps(info)[:600])
