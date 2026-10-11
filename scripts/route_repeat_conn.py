"""pcb-r6xi: write dbg/conn.json = (net, uuidA, uuidB) of the GNDA connection of the pre_fallback board of rx1 (same call as fallback)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

B = ROOT / "runs/builder/route-repeat"
pre = B / "rx1/keep/pre_fallback.kicad_pcb"
r = drc.run(pre, rules_from=B / "rx1/fr-work/input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
c = fallback.connections(r["report"])
print(c)
(B / "dbg").mkdir(exist_ok=True)
(B / "dbg/conn.json").write_text(json.dumps({"net": c[0][0], "ua": c[0][1], "ub": c[0][2]}))
