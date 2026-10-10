"""pcb-x07 step 1c: sweep table v3/s2/s3/s4/ref -> runs/builder/placement-v4/sweep.tsv; rungs; rule-5 failures; s2nd.txt."""
import collections
import csv
import json
import statistics as st
from pathlib import Path

B = Path("runs/builder")
SET = [("v3", B / "placement-v3", "compare_v3.tsv"), ("s2", B / "placement-v4-s2", "compare_v4.tsv"),
       ("s3", B / "placement-v4-s3", "compare_v4.tsv"), ("s4", B / "placement-v4-s4", "compare_v4.tsv")]
KEY = ("motor", "74Logic", "1-Wire", "a123", "rgb-led")
cmp = {n: {x["board"]: x for x in csv.DictReader(open(d / f), delimiter="\t")} for n, d, f in SET}
rung = {}
for n, d, _ in SET:
    p = d / "p0.jsonl"
    rung[n] = {json.loads(l)["board"]: json.loads(l).get("channel") for l in open(p)} if p.exists() else {}
fails = {}
for n in ("s2", "s3", "s4"):
    fails[n] = [(r["board"], r["conflicts"]) for r in map(json.loads, open(B / f"placement-v4-{n}/pad_check.jsonl")) if r["conflicts"] != 0]
print("rule5 pad conflicts:", json.dumps(fails))
for n in ("s2", "s3", "s4"):
    print(n, "rungs", dict(collections.Counter(rung[n].values())))
boards = sorted(cmp["s2"])
hv3 = {b: float(cmp["v3"][b]["hpwl_v"]) for b in boards}
cols = ("rung", "area_ratio", "gap_med", "rudy_peak", "rudy_p95", "hpwl_over_v3")


def val(n, b, c):
    r = cmp[n][b]
    return {"rung": rung[n].get(b), "area_ratio": float(r["area_v"]) / float(r["area_ref"]),
            "gap_med": float(r["gap_med_v"]), "rudy_peak": float(r["rudy_peak_v"]), "rudy_p95": float(r["rudy_p95_v"]),
            "hpwl_over_v3": float(r["hpwl_v"]) / hv3[b]}[c]


rows = []
sel = [(b, [t for t in KEY if t in b][0]) for b in boards if any(t in b for t in KEY)]
for b, tag in sel + [(None, "median35")]:
    for n in ("v3", "s2", "s3", "s4", "ref"):
        row = [tag, n]
        for c in cols:
            if n == "ref":
                if c in ("rung", "hpwl_over_v3"):
                    v = ""
                elif b is None:
                    v = st.median(float({"area_ratio": 1.0, "gap_med": cmp["s2"][x]["gap_med_ref"], "rudy_peak": cmp["s2"][x]["rudy_peak_ref"],
                                         "rudy_p95": cmp["s2"][x]["rudy_p95_ref"]}[c]) for x in boards)
                else:
                    r = cmp["s2"][b]
                    v = {"area_ratio": 1.0, "gap_med": float(r["gap_med_ref"]), "rudy_peak": float(r["rudy_peak_ref"]),
                         "rudy_p95": float(r["rudy_p95_ref"])}[c]
            elif b is None:
                xs = [val(n, x, c) for x in boards]
                xs = [x for x in xs if x is not None]
                v = st.median(xs) if xs else ""
            else:
                v = val(n, b, c)
            row.append(round(v, 3) if isinstance(v, float) else v)
        rows.append(row)
with open(B / "placement-v4/sweep.tsv", "w") as f:
    f.write("\t".join(("board", "setting") + cols) + "\n")
    for r in rows:
        f.write("\t".join(str(x) for x in r) + "\n")
# S2ND
motor = [b for b in boards if "motor" in b][0]
ok = {}
for n in ("s3", "s4"):
    ok[n] = (val(n, motor, "area_ratio"), not fails[n])
print("motor area_ratio / rule5 ok:", ok)
s2nd = "none"
for n, k in (("s3", "3"), ("s4", "4")):
    if ok[n][0] >= 0.82 and ok[n][1]:
        s2nd = k
        break
open(B / "placement-v4/s2nd.txt", "w").write(s2nd + "\n")
print("S2ND", s2nd)
for r in rows:
    if r[0] in ("median35",) or r[0] == "motor" or "motor" in str(r[0]):
        print(r)
