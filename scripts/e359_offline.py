import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.fr_keepout import lay_both as lb
rows = {}
for l in (R / "runs/builder/e359/lay/rows.jsonl").read_text().splitlines():
    if l.strip():
        r = json.loads(l)
        rows[(r["board"], r["arm"])] = r
bs = sorted({b for b, a in rows if a == "SRT"} & {b for b, a in rows if a == "SW1T"})
out = []
for b in bs:
    js = []
    for a in ("SRT", "SW1T"):
        try:
            js.append((a, json.loads((R / "runs/builder/e359/lay/work" / b / a / "lay.json").read_text().strip().splitlines()[-1])))
        except Exception:
            js.append((a, None))
    i = lb.pick(js)
    rd = max(("SRT", "SW1T"), key=lambda a: rows[(b, a)].get("laid_mm") or 0)
    tot = [((j or {}).get("timing") or {}).get("total_s") or 0 for _, j in js]
    out.append(dict(board=b, pick=None if i is None else js[i][0], reader=rd, mm=[round(lb.laid_mm(j), 1) if j else None for _, j in js],
                    reader_mm=[rows[(b, a)].get("laid_mm") for a in ("SRT", "SW1T")], sum_s=round(sum(tot), 1)))
Path(R / "runs/builder/e359/offline.json").write_text(json.dumps(out, indent=1))
print(len(out), "boards; mismatches:", sum(o["pick"] != o["reader"] for o in out), "; sum>1200:", sum(o["sum_s"] > 1200 for o in out))
for o in sorted(out, key=lambda o: o["sum_s"])[:3]:
    print(o)
