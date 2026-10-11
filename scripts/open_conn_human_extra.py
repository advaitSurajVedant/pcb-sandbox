"""pcb-bouu helper: extra lines for the README from summary.json, boards.tsv, conn.tsv."""
import collections
import json

D = "runs/builder/open-conn-human/"
s = json.load(open(D + "summary.json"))
print("reach", s["A"]["reach_over_56"])
print("B pass", len(s["B"]["ref_p0_pass_boards"]), "fail", len(s["B"]["ref_p0_fail_boards"]))
rows = [ln.split("\t") for ln in open(D + "boards.tsv").read().splitlines()[1:]]
conn = [ln.split("\t") for ln in open(D + "conn.tsv").read().splitlines()[1:]]
ends = collections.Counter(r[12][:110] for r in rows if r[0] == "B")
for k, v in ends.most_common(8):
    print(v, k)
for grp in ("pass", "fail"):
    bs = {r[1] for r in rows if r[0] == "B" and ((r[2] == "pass") == (grp == "pass"))}
    c = collections.Counter(x[6] for x in conn if x[0] == "B" and x[1] in bs)
    print(grp, len(bs), dict(c))


def num(x):
    return int(x) if x not in ("None", "") else None


fewer = sum(1 for r in rows if num(r[7]) is not None and num(r[8]) is not None and num(r[7]) < num(r[8]))
print("routed fewer zones than human:", fewer, "of", len(rows))
print("input zones > 0:", sum(1 for r in rows if num(r[6])))
print("human zones > 0:", sum(1 for r in rows if num(r[8])))

import sys
sys.path.insert(0, ".")
from scripts.open_conn_human import part_a_boards  # noqa: E402

A = part_a_boards()
bd = {r[1]: json.loads(r[4]) for r in rows if r[0] == "A"}
same = sum(1 for b, v in A.items() for rn in ("c1", "c2", "c3") if bd[b][rn] == v[rn][2])
tot = sum(1 for b, v in A.items() for rn in ("c1", "c2", "c3"))
print("part A DRC count == row unconnected_legal:", same, "of", tot)
diff = [(b[8:30], rn, bd[b][rn], v[rn][2]) for b, v in A.items() for rn in ("c1", "c2", "c3") if bd[b][rn] != v[rn][2]]
print(diff[:6])
tab = [ln.split("\t") for ln in open("runs/builder/pool-ref-route/table.tsv").read().splitlines()]
h = tab[0]
st = collections.Counter(r[h.index("stage_ref_r1")] for r in tab[1:] if r[h.index("reading")] == "ROUTER-BOUND")
print("stage_ref_r1 of the 17:", dict(st))
