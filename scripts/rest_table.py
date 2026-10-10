"""pcb-ho3: runs/builder/placement-rest/table.tsv (35 rows) and the rule's clauses (informational)."""
import json
from pathlib import Path

R = Path("runs/builder")
O = R / "placement-rep"
rep = set(json.load(open(O / "boards.json")))


def load(p):
    d = {}
    for line in open(p / "route.jsonl"):
        r = json.loads(line)
        d[r["board"]] = r
    return d


extra = {}
for v in ("v3", "v4"):
    extra[v] = [load(R / ("placement-" + v))] + [load(O / (v + "-r%d" % r)) for r in (2, 3)]
    extra[v + "x"] = load(R / ("placement-rest-" + v)) if (R / ("placement-rest-" + v)).exists() else {}
boards = sorted(extra["v3"][0])
out = ["board\tT0_v3\tT1_v3\tT2_v3\tT3_v3\twall_v3\tT0_v4\tT1_v4\tT2_v4\tT3_v4\twall_v4\truns"]
s = {"v3": 0.0, "v4": 0.0}
one = {"v3": 0, "v4": 0}
bad_t0t1 = 0
below, differs, t3w, t3b = [], [], 0, 0
for b in boards:
    cells = {}
    for v in ("v3", "v4"):
        rs = [x[b] for x in extra[v] if b in x] if b in rep else [extra[v][0][b]]
        n = len(rs)
        m = lambda k: sum(float(r[k]) for r in rs) / n
        cells[v] = (rs, m("T2"), m("T3"), m("wall_s"), n)
        if any(str(r["T0"]).lower() not in ("1", "true", "ok", "pass", "0.0", "none") and r["T0"] not in (True, 1) for r in rs):
            pass
        if v == "v4" and any(r["T1"] not in (0, 0.0) for r in rs):
            bad_t0t1 += 1
        s[v] += cells[v][1]
        one[v] += cells[v][1] >= 0.99999
    a, c = cells["v3"], cells["v4"]
    if c[1] < a[1] - 0.03 + 1e-9:
        below.append((b, round(a[1], 4), round(c[1], 4), a[4]))
    if b not in rep and (abs(a[1] - c[1]) > 1e-9 or abs(a[2] - c[2]) > 1e-9):
        differs.append(b)
    if c[2] > a[2] + 1e-9:
        t3w += 1
    if c[2] < a[2] - 1e-9:
        t3b += 1
    f = lambda cc, v: "\t".join([str(cc[0][0]["T0"]), str(cc[0][0]["T1"]), "%.4f" % cc[1], "%.2f" % cc[2], "%.1f" % cc[3]])
    out.append("\t".join([b, f(a, "v3"), f(c, "v4"), str(a[4])]))
Path(R / "placement-rest" / "table.tsv").write_text("\n".join(out) + "\n")
print(json.dumps({"rows": len(boards), "sumT2_v3": round(s["v3"], 4), "sumT2_v4": round(s["v4"], 4),
                  "T2eq1": one, "v4_T1_nonzero_boards": bad_t0t1, "below_.03": below,
                  "differs_1run": len(differs), "T3_v4_worse": t3w, "T3_v4_better": t3b}))
print(sorted(set(r["T0"] for v in extra["v4"] for r in v.values())))
