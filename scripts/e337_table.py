import json, collections
rows = [json.loads(l) for l in open("runs/builder/e337/rows.jsonl")]
tr = {r[0] for r in json.load(open("runs/builder/e335/train30.json"))}
named = ["kitspace_Control_20Board", "srambo_1_srambo_1", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["arm"]] = r
out = []
win = {a: {"n": 0, "t": 0} for a in "OL"}
cov = collections.defaultdict(list)
reasons = {a: collections.Counter() for a in "OL"}
bad = collections.Counter()
for b in named + sorted(tr):
    d = by[b].get("D")
    if not d or d.get("status") != "ok":
        out.append("%s D not ok" % b); continue
    line = "%-34s D %7.1f w%3d c%.2f" % (b[:34], d["kept_mm"], d["wires"], d["coverage"] or 0)
    for a in "DOL":
        r = by[b].get(a)
        if not r or r.get("status") != "ok":
            bad[(a, (r or {}).get("status"))] += 1; continue
        cov[a].append(r["coverage"] or 0)
        if a == "D":
            continue
        reasons[a].update(r["reasons"])
        w = r["kept_mm"] >= 1.2 * d["kept_mm"] and r["kept_mm"] > d["kept_mm"] + 1 and r["wires"] >= d["wires"]
        win[a]["n" if b in named else "t"] += w
        line += " | %s %7.1f w%3d c%.2f %s" % (a, r["kept_mm"], r["wires"], r["coverage"] or 0, "WIN" if w else "")
    out.append(line)
for a in "OL":
    out.append("arm %s: named %d/4  train %d/30" % (a, win[a]["n"], win[a]["t"]))
out.append("mean coverage: " + str({k: round(sum(v) / len(v), 3) for k, v in cov.items()}))
out.append("non-ok: %s" % dict(bad))
for a in "OL":
    out.append("lay rejections arm %s: %s" % (a, dict(reasons[a])))
open("runs/builder/e337/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[-8:]))
