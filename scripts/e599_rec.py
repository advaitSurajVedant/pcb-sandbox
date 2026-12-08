"""E599: record rows (3 runs) per board -> runs/e599/record.json {board: [[opens,shorts,drc], x3], clean3: bool}."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out = {}
for r in (1, 2, 3):
    p = ROOT / ("runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r%d/place-v2-rs2/rows.jsonl" % r)
    for l in open(p):
        x = json.loads(l)
        t = x.get("tiers") or {}
        d = t.get("detail") or {}
        out.setdefault(x["board"], []).append([d.get("unconnected_legal"), t.get("T1_shorts"), t.get("T3_drc_errors")])
        if r == 1 and x["board"].startswith("Das"):
            print(sorted(x.keys())[:40], json.dumps(t)[:300])
(ROOT / "runs/e599").mkdir(exist_ok=True)
res = {b: {"runs": v, "clean3": len(v) == 3 and all(a == [0, 0, 0] for a in v)} for b, v in out.items()}
json.dump(res, open(ROOT / "runs/e599/record.json", "w"), indent=1)
print(len(res), "boards; clean3:", sum(v["clean3"] for v in res.values()))
