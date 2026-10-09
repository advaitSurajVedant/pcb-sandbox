"""Build runs/builder/reharvest/report.md from results.jsonl (pcb-gv2). Prints a one-line JSON of counts."""
import json
from collections import Counter
from pathlib import Path

RH = Path(__file__).resolve().parent.parent / "runs" / "builder" / "reharvest"
rows = [json.loads(ln) for ln in (RH / "results.jsonl").read_text().splitlines()]


def best(r):
    """The run with the higher T2, then lower T3 (refill preferred on ties)."""
    runs = [x for x in (r.get("refill"), r.get("norefill")) if x]
    if not runs:
        return {}
    return max(runs, key=lambda x: (x.get("T2") or 0, -(x.get("T3") or 0)))


lines = ["| id | rules_source | T1 | T2 | T3 | top DRC types | netless_frac | status |", "|---|---|---|---|---|---|---|---|"]
c = Counter()
by_rules = Counter()
for r in rows:
    b = best(r)
    t1, t2, t3 = b.get("T1"), b.get("T2"), b.get("T3")
    types = ", ".join(f"{k}:{v}" for k, v in (b.get("error_types") or [])[:3])
    nf = r.get("netless_frac")
    lines.append(f"| {r['id'].split(':', 2)[1]}:{r['id'].split(':', 2)[2].rsplit('/', 1)[-1]} | {r.get('rules_source', '-')} | {t1} | "
                 f"{t2 if t2 is None else round(t2, 3)} | {t3} | {types} | {nf} | {r['status']} |")
    c[r["status"]] += 1
    by_rules[r.get("rules_source", "-")] += 1
    if r["status"] == "reject" and b:
        if t1 == 0 and t2 is not None and t2 >= 1:
            c["t3_only"] += 1
        if t2 is not None and t2 < 1:
            c["t2_lt_1"] += 1
        if t1:
            c["t1_gt_0"] += 1
    if nf is not None and nf > 0.5:
        c["netless_gt_0.5"] += 1
counts = {"rows": len(rows), **c, "by_rules_source": dict(by_rules),
          "heads": sorted({r["head"][:7] for r in rows if r.get("head")}).__len__()}
(RH / "report.md").write_text("# Reharvest of rejected GitHub references (pcb-gv2, informational)\n\n"
                              f"Counts: {json.dumps(counts)}\n\nT1/T2/T3 from the better of refill / no-refill run. "
                              "pass = accepted by process() with no data/ writes.\n\n" + "\n".join(lines) + "\n")
print(json.dumps(counts))
