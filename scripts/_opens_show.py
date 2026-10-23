import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, metrics
from router.fr_keepout import fallback
d = Path(sys.argv[1])
for f in ("input.kicad_pcb", "routed.kicad_pcb"):
    r = drc.run(d / f, rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    print(f, r["errors"])
    for o in fallback.connections_pos(r["report"]):
        print(o)
