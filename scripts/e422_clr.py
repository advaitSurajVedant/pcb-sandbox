"""E422: the clearance the finisher grid uses vs the board's own rule, per board. usage: /usr/bin/python3 scripts/e422_clr.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402

for name, w in (("kitspace_PSLab", 0.305), ("ponchoeduciaaiot_ponchoeduciaaiot", 0.5), ("nunchuk_rf_hw_NunchukRF_V3", 0.203)):
    A = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % name)))
    F = MF.Finisher(str(ROOT / A["routed"]), str(ROOT / A["input"]))
    gr = F.grid(w)
    print("CLR", name, "autopsy rule", A["rules"]["clearance"], "finisher rules", F.rules["clearance"], "grid clr", gr.clr, "g", round(gr.g, 3))
