"""pcb-512 step 5 (4): T0 of the data/ reference against the screening router's routed file, 3 boards."""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import metrics  # noqa: E402

ids = json.load(open(R / "data/manifests/place-v1.json"))["ids"]
out = {}
for b in (ids[0], ids[len(ids) // 2], ids[-1]):
    d = R / "data/boards/placement" / b
    r = metrics.tiers(d / "reference.kicad_pcb", R / "runs/builder/pl/routed" / b / "out.kicad_pcb", None,
                      d / "reference.kicad_pcb")
    out[b] = [r["T0_integrity_ok"], r["T1_shorts"], r["T2_legal_completion"]]
print(json.dumps(out))
