import json
from pathlib import Path

R = Path("runs/builder/pcb-ldt0/step6")
on = json.load(open(R / "structure.json"))["boards"]
v = json.load(open(R / "structure_v34_e10.json"))["boards"]
keys = ["open_spaces", "side_by_side", "wasted_mm2", "via_spots", "bundle_breaks"]
lines = ["", "## ON vs v34 (ratio to designer, per board; ON/v34; lower is tidier)", "",
         "| board | " + " | ".join(keys) + " |", "|" + "---|" * (1 + len(keys))]
better = {k: 0 for k in keys}
worse = {k: 0 for k in keys}
for b in on:
    a, c = on[b].get("ratio") or {}, v.get(b, {}).get("ratio") or {}
    cells = []
    for k in keys:
        x, y = a.get(k), c.get(k)
        if x is None or y is None:
            cells.append("-")
            continue
        cells.append(f"{x:.2f}/{y:.2f}")
        if x < y - 1e-3:
            better[k] += 1
        elif x > y + 1e-3:
            worse[k] += 1
    lines.append(f"| {b[8:30]} | " + " | ".join(cells) + " |")
lines += ["", "Boards ON tidier / looser than v34: " + ", ".join(f"{k} {better[k]}/{worse[k]}" for k in keys)]
with open(R / "step7.md", "a") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines[-1:]))
