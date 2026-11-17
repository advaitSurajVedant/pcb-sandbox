import json, itertools, os
INF = float("inf")
R = "runs/eval/fr-keepout@v%d-e14-%s/dev-v2-rs2/results.jsonl"


def load(v, s):
    d = {}
    for line in open(R % (v, s)):
        r = json.loads(line)
        t = r.get("tiers") or {}
        det = t.get("detail") or {}
        u = det.get("unconnected_legal")
        bad = (u is None) or (t.get("T1_shorts") or 0) > 0 or r.get("status") != "ok"
        d[r["board"].replace("pcbench__", "")] = INF if bad else u
    return d


D = {(v, s): load(v, s) for v in (71, 72) for s in ("t1", "t2", "t3", "q1")}
T = ("t1", "t2", "t3")
boards = sorted(set.intersection(*[set(D[(v, s)]) for v in (71, 72) for s in T]))


def mean(x):
    return sum(x) / len(x)


rows = []
for b in boards:
    a = [D[(71, s)][b] for s in T]
    c = [D[(72, s)][b] for s in T]
    port = mean([min(D[(71, s)][b], D[(72, s)][b]) for s in T])
    ctl = mean([min(D[(71, x)][b], D[(71, y)][b]) for x, y in itertools.combinations(T, 2)])
    rows.append((b, a, c, mean(a), mean(c), port, ctl))
out = ["| board | v71 t1,t2,t3 | v72 t1,t2,t3 | v71 mean | v72 mean | portfolio | control |",
       "|---|---|---|---|---|---|---|"]
for b, a, c, ma, mc, p, k in rows:
    out.append("| %s | %s | %s | %.1f | %.1f | %.2f | %.2f |" % (b, a, c, ma, mc, p, k))
tp = sum(r[5] for r in rows)
tc = sum(r[6] for r in rows)
out.append("| TOTAL (%d boards) | | | %.1f | %.1f | %.2f | %.2f |" % (
    len(rows), sum(r[3] for r in rows), sum(r[4] for r in rows), tp, tc))
q = {b: [D[(71, "q1")].get(b), D[(72, "q1")].get(b)] for b in boards}
out.append("q1 v71,v72 (informational): " + json.dumps(q))
os.makedirs("runs/builder/e565", exist_ok=True)
open("runs/builder/e565/table.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
print("gain", tc - tp)
