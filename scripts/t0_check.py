"""Print T0 integrity and its detail for runs/builder/6sx/<tag> dirs: uv run python -m scripts.t0_check tag..."""
import sys
from pathlib import Path

from eval import metrics

for t in sys.argv[1:]:
    d = Path("runs/builder/6sx") / t
    r = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 10)
    det = {k: v for k, v in r["detail"].items() if "integ" in k.lower() or "fail" in k.lower() or "T0" in k}
    print(t, r["T0_integrity_ok"], str(det)[:300])
