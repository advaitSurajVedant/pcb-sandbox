"""pcb-x07: v3 -> v4 -> reference table on the 5 boards of interest, from compare_v3.tsv and compare_v4.tsv."""
import csv


def rd(p):
    return {x["board"]: x for x in csv.DictReader(open(p), delimiter="\t")}


a = rd("runs/builder/placement-v3/compare_v3.tsv")
b = rd("runs/builder/placement-v4/compare_v4.tsv")
ks = ("hpwl", "area", "gap_med", "rudy_peak", "rudy_p95", "rudy_mean_used")
for n in b:
    if any(t in n for t in ("motor-3", "74Logic", "1-Wire", "rgb-led", "a123")):
        print(n[:16], " ".join(f"{k} {a[n][k + '_v']}>{b[n][k + '_v']}|{b[n][k + '_ref']}" for k in ks))
r = [(float(b[n]["hpwl_v"]) / float(a[n]["hpwl_v"]), n[:20]) for n in b]
print("max hpwl rise", max(r), "mean", sum(x for x, _ in r) / len(r))
