"""Join runs/builder/e346/rows.jsonl (R) and rows_P.jsonl (P) into armP.txt."""
import json
from pathlib import Path
d = Path("runs/builder/e346")
R = {r["board"]: r for r in map(json.loads, open(d / "rows.jsonl")) if r.get("board")}
P = {r["board"]: r for r in map(json.loads, open(d / "rows_P.jsonl")) if r.get("board")}
out = ["board | des | R kept | R cov | P kept | P cov"]
tr = tp = td = 0
cr, cp = [], []
for n in sorted(R):
    r, p = R[n], P.get(n)
    if not p:
        continue
    cv = lambda x: x["O"] / x["D"] if x["D"] else 0
    out.append("%-40s %7.1f %7.1f %.2f %7.1f %.2f" % (n[:40], r["des"], r["kept"], cv(r), p["kept"], cv(p)))
    td += r["des"]; tr += r["kept"]; tp += p["kept"]
    if r["D"]:
        cr.append(cv(r)); cp.append(cv(p))
out.append("POOLED side-by-side: R %.3f  P %.3f (des %.0f)" % (tr / td, tp / td, td))
out.append("MEAN coverage (32 boards with designer copper): R %.3f  P %.3f" % (sum(cr) / len(cr), sum(cp) / len(cp)))
out.append("P >= .40 pooled: " + str(tp / td >= 0.40))
(d / "armP.txt").write_text("\n".join(out) + "\n")
print(out[-3:])
