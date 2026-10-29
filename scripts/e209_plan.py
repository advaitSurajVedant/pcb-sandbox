import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
from router.core.plan import plan_board

for b in sys.argv[1:]:
    d = Path("runs/suites/dev-v2") / b
    des = Path("runs/fixtures") / b.replace("pcbench__", "") / "raw.kicad_pcb"
    r = plan_board(d / "input.kicad_pcb", Path("runs/builder/e209") / b, des)
    v = r.get("vs_designer", {}).get("total", {})
    print(b, "bundles", len(r["bundles"]), "stats", r["stats"], "times", r["times"])
    print("   vs designer", json.dumps(v))
