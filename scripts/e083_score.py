"""E083: score a written board with the scorer tiers and the autopsy; prints one JSON line.
usage: python3 scripts/e083_score.py <input.kicad_pcb> <routed.kicad_pcb> [<label>]
"""
import json
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from eval import metrics  # noqa: E402
import autopsy as A  # noqa: E402

inp, routed = sys.argv[1], sys.argv[2]
o = metrics.tiers(inp, routed)
d = o.get("detail", {})
res = A.autopsy(routed, inp, crossings_budget=0.1)
out = {k: v for k, v in o.items() if k != "detail" and not isinstance(v, (dict, list))}
out["error_types"] = d.get("error_types")
out["unconnected_legal"] = d.get("unconnected_legal")
out["autopsy_opens"] = res["opens"]
out["autopsy_classes"] = res["classes"]
json.dump(out, open(sys.argv[3], "w"), indent=0, default=str)
print(json.dumps({k: out[k] for k in out if k.startswith("T") or k.startswith("auto") or k == "error_types"}, default=str)[:900])
