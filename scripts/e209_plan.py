"""usage: e209_plan.py <board dir name> [via_cost] [out suffix] [png 0/1]  -> runs/builder/e209/<board><suffix>/"""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
from router.core.plan import plan_board

b = sys.argv[1]
vc = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
suf = sys.argv[3] if len(sys.argv) > 3 else ""
png = (sys.argv[4] != "0") if len(sys.argv) > 4 else True
d = Path("runs/suites/dev-v2") / b
des = Path("runs/fixtures") / b.replace("pcbench__", "") / "raw.kicad_pcb"
r = plan_board(d / "input.kicad_pcb", Path("runs/builder/e209") / (b + suf), des, via_cost=vc, png=png)
v = r.get("vs_designer", {}).get("total", {})
s = r["stats"]
print(b, "via_cost", vc, json.dumps({k: s[k] for k in ("rounds", "overuse", "over_pin", "over_mid", "singles_unrouted")}),
      "times", r["times"].get("plan_search_s"))
print("   vs designer", json.dumps(v))
