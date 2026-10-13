"""pcb-0cxr step 3 wrapper: sets SWS_STEP3=1, then runs screen_width_riser.py <cmd> (prepare | route)."""
import json
import os
import runpy
import sys
from pathlib import Path

os.environ["SWS_STEP3"] = "1"
sys.argv = ["scripts/screen_width_riser.py"] + sys.argv[1:]
runpy.run_path("scripts/screen_width_riser.py", run_name="__main__")
if sys.argv[1:2] == ["prepare"]:
    d = json.loads(Path("runs/builder/riser-width-screen/on2/placed.kicad_pro").read_text())
    names = [c["name"] for c in d["net_settings"]["classes"]]
    n = sum(1 for q in d["net_settings"]["netclass_patterns"] if q["netclass"] == "escape02")
    assert names == ["Default", "escape02", "wide"] and n == 33, (names, n)
    print(json.dumps({"order": names, "escape02_patterns": n}))
