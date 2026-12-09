import json, glob
rows = [json.load(open(f)) for f in sorted(glob.glob("runs/e611/rows/*.json"))]
rows.sort(key=lambda r: r["board"] != "P8000_WDC_Emulator_P8000_WDC_Emulator")
json.dump(rows, open("runs/e611/step1.json", "w"), indent=1)
p = rows[0]
L = ["STOP: P8000 removed %d of %d vias on its over-designer nets (%.1f pct, bar 25); best other board srambo %.1f pct. 0 new opens, 0 new DRC (informational, v74)." % (p["vias_removed"], p["vias_on_over"], p["pct_removed"], [r for r in rows if r["board"].startswith("srambo")][0]["pct_removed"]),
     "Step 0 count: board | nets over designer (non-power) | with through-hole pad | vias on them | excess | power nets skipped",
     "|board|nets|th nets|vias|excess|power|", "|---|---|---|---|---|---|"]
for r in rows:
    L.append("|%s|%d|%d|%d|%d|%d|" % (r["board"][:28], r["nets_over"], r["nets_with_th_pad"], r["vias_on_over"], r["excess"], r["power_over_nets"]))
L += ["Step 1: legs with vias (>=2 pads) | by ends both/one/none through-hole | tried | maze found | blocked | kept by DRC | removed",
      "|board|legs w/ via|th both/one/none|tried|found|blocked|kept|removed|pct|new opens|new DRC|", "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    L.append("|%s|%d|%d/%d/%d|%s|%s|%s|%s|%s|%s|%s|%s|" % (r["board"][:28], r["legs_via"], r["ends_both_th"], r["ends_one_th"], r["ends_none_th"], r.get("legs_tried"), r.get("legs_laid_found"), r.get("blocked"), r.get("legs_kept"), r.get("vias_removed"), r.get("pct_removed"), r.get("new_opens"), r.get("new_drc")))
L += ["Blocked reasons: 'no path either layer' dominates (P8000 29 of 36 tried legs); power nets skipped by count above.",
      "Of maze-found legs, most fail DRC (shorts, clearance, crossings) as one-layer paths: P8000 5 of 7.",
      "E576 baseline (whole-net, srambo t3 row): 1 of 9 lone vias; this per-leg: srambo 3 of 58 on a wider net set.",
      "Files: scripts/e611_legs.py, runs/e611/rows/*.json, step1.json."]
open("runs/e611/step1.md", "w").write("\n".join(L) + "\n")
print(len(L))
