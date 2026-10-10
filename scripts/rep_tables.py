"""pcb-mk6: rep_table.tsv (12 rows) and rep_fr1.tsv (72 rows) in runs/builder/placement-rep."""
import json
import re
from pathlib import Path

R = Path("runs/builder")
O = R / "placement-rep"
boards = json.load(open(O / "boards.json"))
src = {("v3", 1): R / "placement-v3", ("v4", 1): R / "placement-v4"}
for v in ("v3", "v4"):
    for r in (2, 3):
        src[(v, r)] = O / (v + "-r" + str(r))
rows = {}
for k, p in src.items():
    rows[k] = {}
    for line in open(p / "route.jsonl"):
        d = json.loads(line)
        rows[k][d["board"]] = d


def sep(a, b, better_high):
    if len(set(a + b)) == 1:
        return "same"
    if not better_high:
        a, b = [-x for x in a], [-x for x in b]
    if min(b) > max(a):
        return "up"
    if max(b) < min(a):
        return "down"
    return "overlap"


def f(x):
    return "" if x is None else "%.4f" % x


cells = [(v, r) for v in ("v3", "v4") for r in (1, 2, 3)]
counts = {"T2": {}, "T3": {}}
hdr = ["board"] + ["T2_%sr%d" % c for c in cells] + ["T3_%sr%d" % c for c in cells] + ["T0T1_fail", "sep_T2", "sep_T3"]
out = ["\t".join(hdr)]
for b in boards:
    rr = {c: rows[c][b] for c in cells}
    t2 = {c: rr[c].get("T2") for c in cells}
    t3 = {c: rr[c].get("T3") for c in cells}
    fail = ["%sr%d" % c for c in cells if (not rr[c].get("T0", False)) or rr[c].get("T1", 0) != 0 or "error" in rr[c]]
    s2 = sep([t2[("v3", r)] for r in (1, 2, 3)], [t2[("v4", r)] for r in (1, 2, 3)], True)
    s3 = sep([t3[("v3", r)] for r in (1, 2, 3)], [t3[("v4", r)] for r in (1, 2, 3)], False)
    counts["T2"][s2] = counts["T2"].get(s2, 0) + 1
    counts["T3"][s3] = counts["T3"].get(s3, 0) + 1
    out.append("\t".join([b] + [f(t2[c]) for c in cells] + [str(t3[c]) for c in cells] + [",".join(fail) or "-", s2, s3]))
(O / "rep_table.tsv").write_text("\n".join(out) + "\n")
fr = ["board\tplacement\trun\tunrouted_end_pass\tnets\tstage_s\tfreerouting2_log"]
for b in boards:
    for v in ("v3", "v4"):
        for r in (1, 2, 3):
            d = src[(v, r)] / "routed" / b / "fr-work"
            n = s = ""
            nets = []
            for ln in (d / "freerouting.log").read_text(errors="replace").splitlines():
                m = re.search(r"Net '([^']*)' \((\d+) unrouted connection", ln)
                if m and not n:
                    nets.append(m.group(1) + ":" + m.group(2))
                m = re.search(r"Auto-routing stage completed.*?completed in ([\d.]+) seconds.*?\((\d+) unrouted", ln)
                if m and not n:
                    s, n = m.group(1), m.group(2)
            has2 = "yes" if list(d.glob("freerouting2-*.log")) else "no"
            fr.append("\t".join([b, v, "r%d" % r, n, ",".join(nets) or "-", s, has2]))
(O / "rep_fr1.tsv").write_text("\n".join(fr) + "\n")
print(json.dumps(counts), len(fr) - 1)
