"""pcb-c6x step 2 summary: plain FR vs v19 from scored.jsonl + screen.jsonl tiers; writes runs/builder/c6x/cmp.json"""
import collections
import json

S = {json.loads(ln)["board"]: json.loads(ln) for ln in open("runs/builder/c6x/screen.jsonl")}
R = [json.loads(ln) for ln in open("runs/builder/c6x/scored.jsonl")]


def key(x):  # lexicographic, smaller is better
    if "err" in x:
        return (9,)
    return (0 if x["T0"] else 1, x["T1"] if x["T1"] is not None else 999, -(x["T2"] or 0), x["T3"] if x["T3"] is not None else 999)


cnt = collections.Counter()
rows = []
for r in R:
    t = S[r["board"]]["tier"]
    a, b = key(r["fr"]), key(r["v19"])
    res = "v19" if b < a else "fr" if a < b else "tie"
    both_clean = bool(r["fr"].get("clean")) and bool(r["v19"].get("clean"))
    cnt[(t, res)] += 1
    rows.append({"board": r["board"], "tier": t, "res": res, "both_clean": both_clean, "fr_clean": r["fr"].get("clean"),
                 "v19_clean": r["v19"].get("clean"), "fr": key(r["fr"]), "v19": key(r["v19"])})
tot = collections.Counter(x["res"] for x in rows)
summ = {"n": len(rows), "res": dict(tot), "by_tier": {f"{k[0]}:{k[1]}": v for k, v in sorted(cnt.items())},
        "both_clean_tie": sum(1 for x in rows if x["both_clean"] and x["res"] == "tie"),
        "neither_clean": sum(1 for x in rows if not x["fr_clean"] and not x["v19_clean"]),
        "T0_false": sum(1 for r in R for k in ("fr", "v19") if not r[k].get("T0"))}
json.dump({"summary": summ, "rows": rows}, open("runs/builder/c6x/cmp.json", "w"), indent=0)
print(json.dumps(summ))
