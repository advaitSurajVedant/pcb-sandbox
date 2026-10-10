"""pcb-yf8: merge pad_check into rows.jsonl, write summary.json (placement-v3-pool)."""
import json
from collections import defaultdict
from pathlib import Path

O = Path(__file__).resolve().parent.parent / "runs/builder/placement-v3-pool"
pc = {}
for x in open(O / "pad_check.jsonl"):
    d = json.loads(x)
    pc[d["board"]] = d["conflicts"]
rows = [json.loads(x) for x in open(O / "rows.jsonl")]
for r in rows:
    r["pad_conflicts"] = pc.get(r["board"])
open(O / "rows.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows))
S = {}
for g in (True, False):
    rs = [r for r in rows if r["ref_p0"] is g]
    cl = defaultdict(list)
    for r in rs:
        if r["placed"] is not True:
            cl["placer:" + str(r["placed"]) + ":" + str(r["input_error"])[:60]].append(r["board"])
        elif not r["p0_ok"]:
            cl[str(r["p0_reason"])[:80]].append(r["board"])
    S["ref_p0=%s" % g] = {
        "boards": len(rs), "placed": sum(r["placed"] is True for r in rs), "p0_ok": sum(bool(r["p0_ok"]) for r in rs),
        "pad_clean": sum(r["pad_conflicts"] == 0 for r in rs),
        "pad_conflicts_total": sum(max(r["pad_conflicts"] or 0, 0) for r in rs),
        "slowest_placer_s": max((r["placer_s"] or 0) for r in rs),
        "clusters": {k: {"n": len(v), "example": v[0]} for k, v in sorted(cl.items(), key=lambda kv: -len(kv[1]))}}
json.dump(S, open(O / "summary.json", "w"), indent=1)
print(json.dumps(S, indent=1)[:3000])
