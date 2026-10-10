"""Print compare.tsv sorted by router seconds on the placed board; * marks the 7 boards below T2 = 1."""
import csv
import sys

p = sys.argv[1] if len(sys.argv) > 1 else "runs/builder/placement-v3/compare.tsv"
rows = list(csv.DictReader(open(p), delimiter="\t"))
bad = ("motor-3xdrv8833", "74Logic", "sipm-comp", "a123", "anima", "1-Wire", "rgb-led")
cols = ["free", "hpwl_ratio", "area_ratio", "fill_v", "fill_ref", "gap_min_v", "gap_min_ref", "gap_med_v", "gap_med_ref",
        "rudy_peak_v", "rudy_peak_ref", "rudy_p95_v", "rudy_p95_ref", "router_s_v", "router_s_ref", "T2_v"]


def f(x):
    try:
        return "%.3g" % float(x)
    except ValueError:
        return "-"


print("board", *cols)
for r in sorted(rows, key=lambda r: -float(r["router_s_v"] or 0)):
    star = "* " if any(b in r["board"] for b in bad) else "  "
    print(star + r["board"][:22], *[f(r[c]) for c in cols])
