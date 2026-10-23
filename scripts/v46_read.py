"""pcb-vmu9 part 1 (informational): name h1's open connection and the nets of its dangling items."""
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, metrics  # noqa: E402

d = next(Path("runs/builder/fr-keepout-v45-trim/ON/h1").glob("*/"))
rep = drc.run(d / "routed.kicad_pcb", rules_from=d / "routed.kicad_pcb",
              severity_overrides=metrics.POLICY, return_report=True)["report"]
for key in ("unconnected_items", "violations"):
    for v in rep.get(key) or []:
        if v.get("type") in ("unconnected_items", "track_dangling"):
            print(v["type"], [(it.get("description") or "")[:90] for it in v.get("items") or []])
