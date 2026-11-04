"""E332: sort raw.json by lost mm, write table.json, print top rows."""
import json
from pathlib import Path

OUT = Path("runs/builder/e332")
AU = Path("runs/autopsy/fr-keepout@v57-e14-c2/dev-v2-rs2")
rows = []
for x in json.load(open(OUT / "raw.json")):
    s = x["scalars"]
    f = AU / ("pcbench__" + x["board"] + ".json")
    opens = json.load(open(f))["opens"] if f.exists() else 0
    rows.append({"board": x["board"], "designer_mm": s["designer_mm"], "kept_mm": s["kept_mm"],
                 "lost_mm": round(s["designer_mm"] - s["kept_mm"], 1), "bundles": s["bundles"], "wires": s["wires"],
                 "vias_rows_ours": s["ours_vias_grouped"], "vias_rows_designer": s["designer_vias_grouped"],
                 "opens": opens, "clean": opens == 0})
rows.sort(key=lambda r: -r["lost_mm"])
json.dump(rows, open(OUT / "table.json", "w"), indent=1)
print("total", sum(r["designer_mm"] for r in rows), sum(r["kept_mm"] for r in rows), "boards lost>=500:", sum(r["lost_mm"] >= 500 for r in rows))
for r in rows[:14]:
    print("%-42s des %7.0f kept %7.0f lost %7.0f wires %4d rows %3d/%3d opens %s" % (
        r["board"][:42], r["designer_mm"], r["kept_mm"], r["lost_mm"], r["wires"], r["vias_rows_ours"], r["vias_rows_designer"], r["opens"]))
