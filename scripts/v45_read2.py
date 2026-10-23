"""pcb-evgl part 1b (informational): scorer's own raw vs legal opens on the stored Hort boards."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

H = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
for r in ("v44-e11-r1", "v40-e11-r1", "v40-e11-r2"):
    d = Path("runs/eval/fr-keepout@%s/dev-v2-rs2/%s/s0" % (r, H))
    w = Path("runs/builder/fr-keepout-v45/stored") / r
    w.mkdir(parents=True, exist_ok=True)
    for f in Path("eval/suites/rs/dev-v2-rs2/" + H).glob("input.*"):
        shutil.copy(f, w / f.name)
    shutil.copy(d / "input.kicad_pcb", w / "input.kicad_pcb")
    for e in (".kicad_pcb", ".kicad_dru", ".kicad_pro"):
        shutil.copy(d / ("routed" + e), w / ("routed" + e))
    t = metrics.tiers(w / "input.kicad_pcb", w / "routed.kicad_pcb", 600)
    x = t.get("detail") or {}
    print(r, "raw", x.get("unconnected_raw"), "legal", x.get("unconnected_legal"), "deleted", x.get("deleted_copper"),
          "err", str(x.get("error"))[:200], "clean", t.get("clean_pass"))
