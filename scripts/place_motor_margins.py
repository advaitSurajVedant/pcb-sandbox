"""pcb-x07 1c-2: motor's free parts by signal-pad count, margin a side at channel 1 and 2 (placer.py's rule), v4 gaps."""
import csv
import sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops  # noqa: E402
from router.place.placer import BIG_NET, CH_MAX, CH_PER_PIN, MARGIN_MM, Problem  # noqa: E402

b = "motor-3xdrv8833-hw_ver1"
d = R / "data/boards/placement" / [x.name for x in (R / "data/boards/placement").iterdir() if "motor-3x" in x.name][0]
dump = pcb_ops.dump(str(d / "input.kicad_pcb"), str(d / "fixed.json"))
P = Problem(dump, 0.0)
cnt = []
for p in P.free:
    cnt.append(sum(1 for n, _, _ in p["var"][0]["pads"] if 2 <= P.net_size[n] <= BIG_NET))


def grp(n):
    return "2" if n <= 2 else "3" if n == 3 else "4-8" if n <= 8 else ">8"


def m(n, ch):
    return MARGIN_MM + ch * min(CH_MAX, CH_PER_PIN * n)


g = Counter(grp(n) for n in cnt)
print("free", len(cnt), "board", d.name)
for k in ("2", "3", "4-8", ">8"):
    ns = [n for n in cnt if grp(n) == k]
    if ns:
        print(f"signal pads {k}: {len(ns)} parts, margin/side ch1 {min(m(n,1) for n in ns):.3f}-{max(m(n,1) for n in ns):.3f},"
              f" ch2 {min(m(n,2) for n in ns):.3f}-{max(m(n,2) for n in ns):.3f}")
# the minimum gap between two boxes of the same group: 2*margin
for k in ("2", "3", "4-8"):
    ns = [n for n in cnt if grp(n) == k]
    if ns:
        mm = sorted(m(n, 1) for n in ns)[len(ns) // 2]
        print(f"group {k}: pair gap at minimum, ch1 {2*mm:.3f}, ch2 {2*(MARGIN_MM + 2*(mm-MARGIN_MM)):.3f}")
for lab, p in (("v3", "placement-v3/compare_v3.tsv"), ("v4 s2", "placement-v4-s2/compare_v4.tsv"),
               ("s3", "placement-v4-s3/compare_v4.tsv"), ("s4", "placement-v4-s4/compare_v4.tsv")):
    for r in csv.DictReader(open(R / "runs/builder" / p), delimiter="\t"):
        if "motor-3x" in r["board"]:
            print(lab, "free", r["free"], "gap_min", r["gap_min_v"], "gap_med", r["gap_med_v"], "ref gap_min", r["gap_min_ref"],
                  "gap_med", r["gap_med_ref"], "area", r["area_v"], "area_ref", r["area_ref"], "fill", r["fill_v"], r["fill_ref"])
