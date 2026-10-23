"""pcb-fvf0 (a) offline: apply trim_overhang to the 3 stored Hort boards, self-score (informational)."""
import shutil, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import trim  # noqa: E402

H = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
for r in ("v44-e11-r1", "v40-e11-r1", "v40-e11-r2"):
    src = Path(f"runs/builder/fr-keepout-v45/stored/{r}")
    out = Path(f"runs/builder/fr-keepout-v45-trim/offline/{r}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out)
    inp = out / "input.kicad_pcb"
    res = {}
    for tag in ("before", "after"):
        if tag == "after":
            info = trim.trim_overhang(out / "routed.kicad_pcb", out / "routed.kicad_pcb", inp, time.monotonic() + 900)
            print(r, "trim", info)
        t = metrics.tiers(inp, out / "routed.kicad_pcb", 600)
        d = t["detail"]
        res[tag] = (d.get("unconnected_legal"), d.get("deleted_copper"), d.get("counted_types"), t.get("T3_drc_errors"))
    print(r, res)
