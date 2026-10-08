"""pcb-r9e step 2: list reference GND copper; add input + GND items one at a time; report which clears starved_thermal."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.argv = sys.argv[:1]
import scripts.r9e_diag as base  # noqa: E402  (runs the net-level trials once on import; cheap)
from eval import sexpr  # noqa: E402

gnd = [c for c in base.cu if base.nets.get(base.net_of(c)) == "GND"]
rows = []
for i, c in enumerate(gnd):
    desc = {k: " ".join(map(str, sexpr.find(c, k)[1:])) for k in ("start", "end", "at", "layer", "width") if sexpr.find(c, k)}
    r = base.trial("gnd#%d" % i, [c])
    rows.append({"i": i, "kind": sexpr.head(c), **desc, "starved": r["starved"], "errors": r["errors"]})
Path("runs/builder/r9e_gnd.json").write_text(json.dumps(rows, indent=1))
for r in rows:
    print(json.dumps(r))
