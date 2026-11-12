import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import sexpr
from router.fr_keepout import rules
W = ROOT / "runs/builder/e513/work"
D = (W / "s0-plain-mppt-2420-hc_mppt-2420-hc/fr-work/board.dsn").read_text(errors="replace")
p = ROOT / "runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/input.kicad_pcb"
_, info = rules.e508_scoped(D, sexpr.parse_file(p), margin_mm=0.0)
print(info.get("fired"), info.get("pads_with_local_clearance"))
