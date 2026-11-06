import json, glob, re, collections
R = collections.defaultdict(list)
for f in sorted(glob.glob("runs/builder/e401/runs/*.json")):
    k = re.match(r".*/(.+_w\d)_r\d", f).group(1)
    R[k].append(json.load(open(f))[0])
L = ["| square | runs whole+no new DRC | whole | dangling | score b->a (per run) | vias b->a | sbs mm b->a |", "|---|---|---|---|---|---|---|"]
ok = gain = 0
for k, rs in R.items():
    good = sum(1 for r in rs if r.get("whole") and not r.get("new_drc"))
    wh = sum(1 for r in rs if r.get("whole"))
    best = max((r["score"][1] - r["score"][0] for r in rs if r.get("score") and r.get("whole") and not r.get("new_drc")), default=None)
    ok += good >= 2; gain += (best is not None and best >= .05)
    r0 = rs[0]
    L.append(f"| {k} | {good}/{len(rs)} | {wh} | {[r.get('dangling') for r in rs]} | {[r['score'] for r in rs if r.get('score')]} | {[r.get('vias') for r in rs][:1]} | {[r.get('sbs') for r in rs][:1]} |")
L.append(f"\nSquares whole with no new DRC in >=2 of 3 runs: {ok} of {len(R)} (bar 8). Squares gaining >=.05 in a clean whole run: {gain} (bar 4).")
open("runs/builder/e401/s1.md", "w").write("# E401 step 1 (informational)\nBase: v63 run c1 routed boards (the e385 window list is from c1). Lifted re-route, E399VIA=1 E400PAD=1, dangling stubs counted apart.\n\n" + "\n".join(L) + "\n")
print(L[-1])
