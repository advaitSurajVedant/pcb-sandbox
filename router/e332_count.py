"""E332: count trunk segments planned by the lay vs bundle wires; save plans to data/trunks-trial/<key>.json."""
import json
from pathlib import Path

from router.fr_keepout import trunk_fix

OUT = Path("runs/builder/e332")
T = Path("data/trunks-trial")
T.mkdir(exist_ok=True)
tab = {r["board"]: r for r in json.load(open(OUT / "table.json"))}
res = []
for b in ["kitspace_Control_20Board", "karabas-nano_karabas-nano-revB", "srambo_1_srambo_1", "tiny-8088_Computer",
          "wavegen_waveform-generator", "Thremal-Printer_thermal_printer", "nunchuk_rf_hw_NunchukRF_V3", "74Logic_SA_ADC_SA-ADC"]:
    o = OUT / b
    lay = json.load(open(o / "lay.json"))
    groups = lay.get("groups", [])
    laid = [g for g in groups if g.get("laid")]
    try:
        d = json.load(open(o / "kept.json"))
    except Exception as e:
        d = {"segments": [], "stats": str(e)}
    k = trunk_fix.board_key(o / "input.kicad_pcb")
    d["board_key"] = k
    d["board"] = "pcbench__" + b
    json.dump(d, open(T / (k + ".json"), "w"))
    t = tab[b]
    nseg = len(d["segments"])
    res.append({"board": b, "lost_mm": t["lost_mm"], "bundle_wires": t["wires"], "groups": len(groups), "groups_laid": len(laid),
                "wires_laid": sum(g["wires"] for g in laid), "segments": nseg, "key": k})
json.dump(res, open(OUT / "counts.json", "w"), indent=1)
for r in res:
    print("%-34s lost %6.0f bwires %3d groups %2d/%2d wires_laid %3d segs %4d" % (
        r["board"][:34], r["lost_mm"], r["bundle_wires"], r["groups_laid"], r["groups"], r["wires_laid"], r["segments"]))
