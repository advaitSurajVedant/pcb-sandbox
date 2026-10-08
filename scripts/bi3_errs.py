"""Print DRC by_type and the first violations of <dir>/routed.kicad_pcb against <dir>/input.kicad_pcb (pcb-bi3)."""
import sys
from pathlib import Path

from eval import drc, metrics

d = Path(sys.argv[1])
r = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY,
            return_report=True)
print(dict(r["by_type"]))
for v in r["report"]["violations"][:8]:
    print(v["type"], v["description"][:80], [i["description"][:50] for i in v["items"]])
