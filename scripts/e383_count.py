"""E383 plan-only count: buses with a planned via row, vias per row, on karabas, P8000, Aleste (no Freerouting)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import via_row  # noqa: E402

R = ROOT / "runs/structure-freeze/dev-v2-rs2"
B = {"karabas": "pcbench__karabas-nano_karabas-nano-revB", "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator",
     "Aleste": "pcbench__Aleste-520EX_aleste"}
lines = ["| board | buses | buses with a row | rows | vias | vias per row | why not (count) |", "|---|---|---|---|---|---|---|"]
for k, f in B.items():
    info, segs, vias = via_row.plan_buses(R / f / "input.kicad_pcb")
    s = via_row.summary(info)
    why = {}
    for r in info:
        if not r["rows"]:
            why[r["why"]] = why.get(r["why"], 0) + 1
    lines.append("| %s | %d | %d | %d | %d | %s | %s |" % (k, s["buses"], s["buses_with_row"], s["rows"], s["vias"], s["vias_per_row"], why))
(ROOT / "runs/builder/e383").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e383/plancount.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
