"""Rank correlation (Spearman) of compare.tsv measures with log(router_s_v / router_s_ref), and AUC for the 7 bad boards."""
import csv
import math
import sys

import numpy as np

p = sys.argv[1] if len(sys.argv) > 1 else "runs/builder/placement-v3/compare.tsv"
rows = list(csv.DictReader(open(p), delimiter="\t"))
bad = ("motor-3xdrv8833", "74Logic", "sipm-comp", "a123", "anima", "1-Wire", "rgb-led")
isbad = np.array([any(b in r["board"] for b in bad) for r in rows])
g = lambda c: np.array([float(r[c]) for r in rows])  # noqa: E731
y = np.log(g("router_s_v") / g("router_s_ref"))
feat = {
    "area_ratio": g("area_ratio"), "hpwl_ratio": g("hpwl_ratio"), "fill_v": g("fill_v"), "fill_v/fill_ref": g("fill_v") / g("fill_ref"),
    "gap_med_v/ref": g("gap_med_v") / g("gap_med_ref"), "gap_med_v": g("gap_med_v"),
    "rudy_peak_v": g("rudy_peak_v"), "rudy_peak_v/ref": g("rudy_peak_v") / g("rudy_peak_ref"),
    "rudy_p95_v": g("rudy_p95_v"), "rudy_p95_v/ref": g("rudy_p95_v") / g("rudy_p95_ref"),
    "rudy_mean_v/ref": g("rudy_mean_used_v") / g("rudy_mean_used_ref"), "free": g("free"),
}


def rk(a):
    return np.argsort(np.argsort(a)).astype(float)


def auc(x, lab):
    pos, neg = x[lab], x[~lab]
    return float(np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg]))


print("measure  spearman_vs_log(router_s ratio)  AUC_bad7")
for k, v in feat.items():
    r = float(np.corrcoef(rk(v), rk(y))[0, 1])
    print("%-18s %+.2f  %.2f" % (k, r, auc(v, isbad)))
print("bad7 log ratio:", ["%.2f" % t for t in y[isbad]], "others median %.2f max %.2f" % (np.median(y[~isbad]), y[~isbad].max()))
