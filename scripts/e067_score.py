"""uv run python scripts/e066_score.py <run>: score runs/builder/e067/s1_r<run>/routed.kicad_pcb"""
import glob
import json
import shutil
import sys

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

run = sys.argv[1]
S = glob.glob("eval/suites/rs/dev-v2-rs2/pcbench__Horticulture*")[0]
out = f"runs/builder/e067/s1_r{run}"
for x in glob.glob(S + "/input.*"):
    if not x.endswith(".kicad_pcb"):
        shutil.copy(x, out + "/routed." + x.split("input.", 1)[1])
R = glob.glob(f"runs/eval/fr-keepout@v40-e11-r{run}/dev-v2-rs2/pcbench__Horticulture*/s0")[0]
shutil.copy(R + "/input.kicad_pcb", out + "/input.kicad_pcb")
for x in glob.glob(S + "/input.*"):
    if not x.endswith(".kicad_pcb"):
        shutil.copy(x, out + "/input." + x.split("input.", 1)[1])
t = metrics.tiers(out + "/input.kicad_pcb",out + "/routed.kicad_pcb", runtime_s=None)
print(run, json.dumps({"T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"],
                       "T3": t["T3_drc_errors"], "clean": t["clean_pass"], "flags": t["flags"],
                       "err": t["detail"].get("error_types"), "error": t["detail"].get("error")})[:900])
