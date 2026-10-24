import glob
import json
import shutil
import sys

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

S = glob.glob("eval/suites/rs/dev-v2-rs2/pcbench__Horticulture*")[0]
for r in sys.argv[1:]:
    d = "runs/builder/e066/s4_Horticulture_r" + r
    for x in glob.glob(S + "/input.*"):
        if not x.endswith(".kicad_pcb"):
            ext = x.split("input.", 1)[1]
            shutil.copy(x, d + "/routed." + ext)
            shutil.copy(x, d + "/input." + ext)
    t = metrics.tiers(d + "/input.kicad_pcb", d + "/routed.kicad_pcb", runtime_s=None)
    print(r, json.dumps(dict(T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=t["T2_legal_completion"],
                             T3=t["T3_drc_errors"], clean=t["clean_pass"])))
