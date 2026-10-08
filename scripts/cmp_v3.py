"""Compare wip result files (runs/tmp/wip/b*.jsonl) with e1 Freerouting smoke results; python -m scripts.cmp_v3."""
import glob
import json


def rows(paths):
    d = {}
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            d[r["board"]] = r.get("tiers") or {}
    return d


def et(r, k):
    return ((r.get("detail") or {}).get("error_types") or {}).get(k, 0)


new = rows(sorted(glob.glob("runs/tmp/wip/b*.jsonl")))
old = rows(["runs/eval/freerouting-2.4.1/smoke/results.jsonl"])
out = []
for b in sorted(new):
    n, o = new[b], old.get(b, {})
    out.append({"board": b, "T2_e1": round(o.get("T2_legal_completion", -1), 3),
                "T2_v3": round(n["T2_legal_completion"], 3), "tw_e1": et(o, "track_width"),
                "tw_v3": et(n, "track_width"), "T1": n["T1_shorts"], "T3_e1": o.get("T3_drc_errors"),
                "T3_v3": n["T3_drc_errors"]})
json.dump(out, open("runs/tmp/wip/compare.json", "w"), indent=1)
for r in out:
    print(*r.values())
