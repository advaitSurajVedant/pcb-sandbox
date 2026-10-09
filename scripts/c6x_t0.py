"""why is T0 false on the twice-resaved input? usage c6x_t0.py <board> <variant>"""
import json
import sys

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

d = f"runs/builder/c6x/b/{sys.argv[1]}/"
t = metrics.tiers(d + "input2.kicad_pcb", d + sys.argv[2] + ".kicad_pcb", 10)
ig = t["detail"].get("integrity", {})
print(json.dumps({"flags": t["flags"], "n": ig.get("n_diffs"), "first": ig.get("first_diffs", [])[:2]}, default=str)[:900])
