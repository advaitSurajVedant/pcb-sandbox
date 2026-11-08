import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "runs/builder/e419"
base = {0: 14, 1: 8, 2: 10}
rows = []
for w in (0, 1, 2):
    for r in json.load(open(R / ("w%d.json" % w))):
        rows.append((w, r))
print("| sq | stuck | lifted | r | arm | stuck laid | lifted back | new DRC | set | KiCad missing (base) |")
print("|---|---|---|---|---|---|---|---|---|---|")
for w, r in rows:
    if "error" in r:
        print("| w%d | %s | | %d | ERR %s |" % (w, r["net"], r["r"], r["error"][:60])); continue
    d = lambda x: sum(x.values()) if isinstance(x, dict) else x
    print("| w%d | %s | %s | %d | A | %s | %d/%d | %s | 1 | %s (%d) |" % (w, r["net"], "+".join(r["lift"]), r["r"], "y" if r["A_stuck_laid"] else "n", r["A_back"], r["A_back_total"], d(r["A_new_drc"]), r["A_kicad_missing"], base[w]))
    if "B_back" in r:
        print("| w%d | %s | %s | %d | B | y (kept) | %d/%d | %s | %d (+%s) | %s (%d) |" % (w, r["net"], "+".join(r["lift"]), r["r"], r["B_back"], r["B_back_total"], d(r["B_new_drc"]), r["B_set"], ",".join(r["B_extra"]), r["B_kicad_missing"], base[w]))
    else:
        print("| w%d | %s | %s | %d | B | y (kept) | s2 output already whole or no blocker %s | | %d | |" % (w, r["net"], "+".join(r["lift"]), r["r"], {k: v for k, v in r.items() if k.startswith("B_round")}, r.get("B_set", 0)))
