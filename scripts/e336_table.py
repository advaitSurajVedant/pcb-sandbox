import json, collections
rows = [json.loads(l) for l in open("runs/builder/e336/rows.jsonl")]
tr = {r[0] for r in json.load(open("runs/builder/e335/train30.json"))}
named = ["kitspace_Control_20Board", "srambo_1_srambo_1", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
by = collections.defaultdict(list)
for r in rows:
    by[r["board"]].append(r)
out = []
win = {"whole": [], "any": []}
wins_opt = collections.Counter()
cov = collections.defaultdict(list)
for b in named + sorted(tr):
    rs = [r for r in by[b] if r.get("status") == "ok"]
    d = next((r for r in rs if r["opt"] == "default"), None)
    if not d:
        out.append("%s NO DEFAULT" % b); continue
    for r in rs:
        if r["scope"] == "all":
            cov[r["opt"]].append(r["coverage"] or 0)
    def best(rr):
        rr = [r for r in rr if r["opt"] != "default" and r["wires"] >= d["wires"]]
        return max(rr, key=lambda r: r["kept_mm"], default=None)
    bw = best([r for r in rs if r["scope"] == "all"]); ba = best(rs)
    for nm, x in (("whole", bw), ("any", ba)):
        w = bool(x and x["kept_mm"] >= 1.2 * d["kept_mm"] and x["kept_mm"] > d["kept_mm"] + 1)
        win[nm].append((b, w))
        if nm == "whole" and w:
            wins_opt[x["opt"]] += 1
    out.append("%-42s def kept %7.1f w%3d cov %.2f | whole %-14s %7.1f w%3d cov %.2f | any %-14s %s %7.1f" % (
        b[:42], d["kept_mm"], d["wires"], d["coverage"] or 0,
        bw["opt"] if bw else "-", bw["kept_mm"] if bw else 0, bw["wires"] if bw else 0, (bw["coverage"] or 0) if bw else 0,
        ba["opt"] if ba else "-", ba["scope"] if ba else "-", ba["kept_mm"] if ba else 0))
for nm in win:
    n4 = sum(w for b, w in win[nm] if b in named); n30 = sum(w for b, w in win[nm] if b in tr)
    out.append("%s: named %d/4  train %d/30" % (nm, n4, n30))
out.append("whole-board winners by option: %s" % dict(wins_opt))
out.append("mean coverage by option (whole board): " + str({k: round(sum(v) / len(v), 3) for k, v in cov.items()}))
bad = collections.Counter(r["status"] for r in rows if r.get("status") != "ok")
out.append("non-ok rows: %s" % dict(bad))
open("runs/builder/e336/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[:4] + out[-6:]))
