"""pcb-bcw0 step 6 part A: counted DRC errors on Horticulture's stored v34 e10 route (builder, informational)."""
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/home/advait/pcb-sandbox")
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
from eval import drc, metrics  # noqa: E402

R = Path("/home/advait/pcb-sandbox")
B = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
d = R / "runs/builder/pcb-bcw0/step6"
d.mkdir(parents=True, exist_ok=True)
E = R / "runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2" / B / "s0"
for f in (R / "eval/suites/rs/dev-v2-rs2" / B).glob("input.*"):
    shutil.copy(f, d / f.name)
shutil.copy(E / "input.kicad_pcb", d / "input.kicad_pcb")
shutil.copy(E / "routed.kicad_pcb", d / "base.kicad_pcb")
for ext in (".kicad_dru", ".kicad_pro"):
    shutil.copy(d / ("input" + ext), d / ("base" + ext))

r = metrics.tiers(d / "input.kicad_pcb", d / "base.kicad_pcb")
det = r["detail"]
rep = drc.run(d / "base.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
out = {"opens": det.get("unconnected_legal"), "errors": r["T3_drc_errors"], "shorts": r["T1_shorts"], "clean": r["clean_pass"],
       "counted": det.get("counted_types"), "err": det.get("error")}
rp = rep["report"]
viol = rp.get("violations", [])
(d.parent / "step6_raw.json").write_text(json.dumps({"summary": out, "violations": viol, "detail": det}, indent=1, default=str))
print(json.dumps(out, default=str)[:1500])
