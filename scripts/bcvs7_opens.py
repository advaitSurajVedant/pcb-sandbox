import sys, json, math, os
sys.path.insert(0, ".")
from pathlib import Path
from eval import drc, metrics
from router.fr_keepout import fallback
d = Path(sys.argv[1])
rep = drc.run(d / "out.kicad_pcb", rules_from=d / "core_stage.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
rows = [(n, [round(v, 1) for v in pa], [round(v, 1) for v in pb], round(math.dist(pa, pb), 1)) for n, ua, ub, pa, pb in fallback.connections_pos(rep["report"])]
json.dump(rows, open(d / "opens.json", "w"))
for r in rows[:12]: print(*r)
