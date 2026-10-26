import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import budget
N = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste",
     "OpenHardwareExG_Shield_OpenHardwareExG_Shield"]
bud = {n: budget.for_board("dev-v2-rs2", "pcbench__" + n)["route_s"] for n in N}
d = {"facts": {
    "PSLab": {"layers": 4, "mm": "72.9x53.6", "pads": 479, "conn": 339, "smd_share": 0.85, "pads_per_cm2": 12.3, "result": "plan wins"},
    "120ch": {"layers": 2, "mm": "76.0x50.8", "pads": 378, "conn": 249, "smd_share": 0.995, "pads_per_cm2": 9.8, "result": "plan wins"},
    "karabas": {"layers": 2, "mm": "101.6x99.7", "pads": 832, "conn": 613, "smd_share": 0.85, "pads_per_cm2": 8.2, "result": "plan loses"},
    "Aleste": {"layers": 2, "mm": "334x193", "pads": 2210, "conn": 1652, "pads_per_cm2": 3.4},
    "ExG": {"layers": 4, "mm": "125x59.7", "pads": 546, "conn": 382, "pads_per_cm2": 7.3}},
    "split": "none by layers (4 and 2 win, 2 loses). Pad density >= 9 splits the 3 boards but is a 3-point fit: not used.",
    "mode": "side-by-side: router/fr_keepout/e148_pick.py (v40 and plan+K15 in parallel, each budget minus 12% (30-120 s) reserve; key shorts, opens, drc errors, vias; ties to v40). Launcher arm e148 in router/e143_launch.py.",
    "dry": {"board": "pwm-2420", "budget": 150, "pick": "v40", "keys": {"v40": [0, 8, 47, 0], "plan15": [0, 22, 49, 0]},
            "elapsed_s": 181.8, "note": "overran 150 s by 32 s (two DRC scorings after 120 s arms); reserve may need to be larger on small boards"},
    "budgets_s": bud}
(root / "runs/builder/e148").mkdir(parents=True, exist_ok=True)
json.dump(d, open(root / "runs/builder/e148/s1.json", "w"), indent=1)
print(bud)
