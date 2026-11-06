"""E384: write runs/builder/e384/table.md from E373 summary (Aleste, karabas) and E381 bundles.txt (P8000, PSLab)."""
import json, re
from pathlib import Path
root = Path(__file__).resolve().parents[1]
e = json.load(open(root / "runs/builder/e373/summary.json"))["per_board"]
L = ["| board | designer mm | ours mm | no trunk | lay short | FR moved/ripped | note |", "|---|---|---|---|---|---|---|"]
for bn, nm in (("pcbench__Aleste-520EX_aleste", "Aleste"), ("pcbench__karabas-nano_karabas-nano-revB", "karabas")):
    d = e[bn]; c = d["classes"]
    L.append(f"| {nm} | {d['designer_mm']} | {d['final_mm']} | {c['no-trunk']} | {c['lay-failed']} | {c['FR-ripped']+c['FR-moved']} | E373 v61 c2 |")
pat = re.compile(r"(\d+) wires\s+(\w+)\s+pitch.*?ours ([\d.]+) mm, (\d+) vias.*?designer ([\d.]+) mm, (\d+) vias")
for nm, p in (("P8000", "p8000"), ("PSLab", "pslab")):
    by = {"same": 0.0, "mirrored": 0.0, "mixed": 0.0}; des = ours = 0.0
    for m in pat.finditer((root / f"runs/builder/e381/{p}/bundles.txt").read_text()):
        w, o, om, ov, dm, dv = m.groups(); om = float(om); dm = float(dm)
        des += dm; ours += min(om, dm); by[o] += max(0.0, dm - om)
    L.append(f"| {nm} | {des:.0f} | {ours:.0f} (oracle arm, kept) | no v61 plan stored | lost by order same/mirrored/mixed: {by['same']:.0f}/{by['mirrored']:.0f}/{by['mixed']:.0f} | - | E381 oracle bundles.txt; no stage split |")
L.append("")
L.append("Choices (layer per stretch, via-row site, pin order) cannot be split from stage data: E373 classes are plan-vs-lay, not per choice.")
(root / "runs/builder/e384/table.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
