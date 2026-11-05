"""E382: bundle vias ours/designer, in rows, plan vs Freerouting-added. Informational."""
import importlib.util, json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("autopsy", root / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = A; sp.loader.exec_module(A)
boards = ["karabas-nano_karabas-nano-revB", "kitspace_120-channel-test-board", "kitspace_PSLab",
          "P8000_WDC_Emulator_P8000_WDC_Emulator", "Aleste-520EX_aleste"]
out = {}
lines = ["| board | bundles | ours vias | ours in rows | designer vias | designer in rows | planned vias | FR-added share | bundles designer row & ours scattered/none |",
         "|---|---|---|---|---|---|---|---|---|"]
(root / "runs/builder/e382").mkdir(parents=True, exist_ok=True)
for bn in boards:
    d = root / "runs/eval/fr-keepout@v61-e14-c3/dev-v2-rs2" / ("pcbench__" + bn) / "s0"
    ref = A._designer(root, "pcbench__" + bn)
    if not (d / "routed.kicad_pcb").exists():
        lines.append(f"| {bn} | no run | | | | | | | |")
        continue
    r = A.bundles_only(d / "input.kicad_pcb", d / "routed.kicad_pcb", ref if ref.exists() else None)
    miss = sum(1 for x in r["list"] if x.get("designer_vias_grouped", 0) > 0 and x["ours_vias_grouped"] < x["designer_vias_grouped"])
    ov = r["ours_vias"]
    out[bn] = {k: r.get(k) for k in ("bundles", "ours_vias", "ours_vias_grouped", "designer_vias", "designer_vias_grouped")}
    out[bn]["miss"] = miss
    lines.append(f"| {bn} | {r['bundles']} | {ov} | {r['ours_vias_grouped']} | {r.get('designer_vias','-')} | {r.get('designer_vias_grouped','-')} | 0 | {'100%' if ov else '-'} | {miss} |")
(root / "runs/builder/e382/table.md").write_text("\n".join(lines) + "\n")
(root / "runs/builder/e382/table.json").write_text(json.dumps(out, indent=1))
print("\n".join(lines))
