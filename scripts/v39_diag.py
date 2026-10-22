import sys
sys.path.insert(0, ".")
from pathlib import Path
from eval import metrics
d = Path(sys.argv[1])
t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
print(t["flags"], str(t["detail"])[:600])
