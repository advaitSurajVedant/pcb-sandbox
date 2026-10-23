import sys
sys.path.insert(0, ".")
from pathlib import Path
from eval import metrics
for r in ("h1", "h2", "w1", "s1"):
    d = next(Path(f"runs/builder/fr-keepout-v45-trim/ON/{r}").glob("*/"))
    t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)["detail"]
    print(r, t.get("counted_types"), t.get("unconnected_legal"))
