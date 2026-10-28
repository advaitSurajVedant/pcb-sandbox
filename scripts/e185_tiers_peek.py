import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root))
from eval import metrics
w = root / "runs/builder/e185/work/Biscay_Blueeye_sipm-fpga/default"
t = metrics.tiers(w / "input.kicad_pcb", w / "routed.kicad_pcb", runtime_s=1)
keys = ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors", "T3_all", "flags")
print(json.dumps({k: t[k] for k in keys}, default=str)[:600])
print(json.dumps(t["detail"], default=str)[:500])
