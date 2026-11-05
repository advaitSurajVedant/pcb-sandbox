"""Per board/arm for runs/builder/e360/smoke (or argv[1]): status, secs, coverage, e360 counts, and failed-leg mm by class (lcls).
Prints one JSON line per row."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e352_table_cls import lcls
d = Path(sys.argv[1] if len(sys.argv) > 1 else "runs/builder/e360/smoke")
for l in open(d / "rows.jsonl"):
    r = json.loads(l)
    out = {k: r.get(k) for k in ("board", "arm", "status", "secs", "coverage", "laid_mm", "kept_mm", "designer_mm", "clr_errs", "groups_laid", "groups")}
    wd = d / "work" / r["board"] / r["arm"]
    try:
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        gs = [g["e360"] for g in lj["groups"] if g.get("e360")]
        out["e360"] = {k: sum(g.get(k, 0) for g in gs) for k in ("wires", "wires_laid", "legs", "blocks", "retries", "retry_ok")}
        cls = {}
        for ln in open(wd / "legs348.jsonl"):
            for lg in json.loads(ln).get("legs", []):
                if not lg["ok"] and lg.get("rt"):
                    c = lcls(lg["rt"]); cls[c] = round(cls.get(c, 0) + lg["mm"], 1)
        out["fail_mm_by_class"] = cls
    except Exception as e:
        out["err"] = str(e)[:50]
    print(json.dumps(out))
