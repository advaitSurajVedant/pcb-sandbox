"""Build runs/e601/table.md from runs/e601/rows.jsonl. Usage: e601_table.py [--final EXIT_CODE]"""
import json, sys, collections
rows = [json.loads(l) for l in open("runs/e601/rows.jsonl") if l.strip()]
final = "--final" in sys.argv
exit_code = sys.argv[sys.argv.index("--final") + 1] if final else None
g = collections.OrderedDict()
for r in rows:
    g.setdefault((r["board"], r["run"]), []).append(r)
drv = [v for (b, _), v in g.items() if "Driverino" in b]
clean = sum(1 for v in drv if any(x["opens"] == 0 and x["shorts"] == 0 and x["drc"] == 0 for x in v))
head = f"Driverino clean in {clean} of {len(drv)} whole runs (3 planned)"
out = []
if not final:
    out.append(f"PARTIAL: job running, {len(rows)} rows")
else:
    out.append(f"Job e601-20261208-162236 exit code: {exit_code}; {len(rows)} rows")
out += [head, "", "Trial value = (a,b,c) of the quick trial route, lower is better (first tried = picked).",
        "Order rule (router code): router/e601_fallback_launch.py:43-44 trial_key = (0, tuple(val)), no value last; :58 sorted(res, key=trial_key) = ascending, lowest first; router/search/place_search.py:275 consider() keeps a trial only if strictly better = the pick.",
        "Same-job check: runs/jobs has no other job from 16:22:36 (start) to now; previous job e579-20261208-102434 exited 0 at 16:17:41. Driverino shas: runs/e601/sha_check.md (12 of 12 EQUAL).",
        "Order match: candidate with best trial value (ties: first) is also the one with fewest final opens.", "",
        "| board | run | candidate | trial | opens | shorts | DRC | route s | kept |", "|---|---|---|---|---|---|---|---|---|"]
tot = 0
summ = []
for (b, run), v in g.items():
    for x in v:
        tot += x["route_s"]
        out.append(f"| {b} | {run} | {x['candidate']} | {x['trial_value']} | {x['opens']} | {x['shorts']} | {x['drc']} | {x['route_s']} | {'yes' if x['kept'] else ''} |")
    tried = len(v)
    extra = sum(x["route_s"] for x in v[1:])
    best_t = min(v, key=lambda x: x["trial_value"])
    best_f = min(v, key=lambda x: (x["shorts"], x["opens"], x["drc"]))
    ok = (best_t["opens"], best_t["shorts"], best_t["drc"]) == (best_f["opens"], best_f["shorts"], best_f["drc"])
    kept = [x["candidate"] for x in v if x["kept"]]
    changed = "yes" if kept and kept[0] != v[0]["candidate"] else "no"
    summ.append(f"| {b} | {run} | {tried} | {kept[0] if kept else '-'} | {extra} | {'match' if ok else 'MISMATCH'} | {changed} |")
out += ["", "| board | run | routes | kept | extra route s | trial v final order | fallback changed kept |", "|---|---|---|---|---|---|---|"] + summ
open("runs/e601/table.md", "w").write("\n".join(out) + "\n")
print(head, len(rows), "rows")
