import json, collections
rows = [json.loads(l) for l in open("runs/builder/e338/rows.jsonl")]
tr = {r[0] for r in json.load(open("runs/builder/e335/train30.json"))}
named = ["kitspace_Control_20Board", "srambo_1_srambo_1", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["arm"]] = r
AR = ["W", "WO"]
out = []
win = {a: {"n": 0, "t": 0} for a in AR}
cov = collections.defaultdict(list)
reasons = {a: collections.Counter() for a in AR}
fol = {a: [0, 0] for a in AR}
bad = collections.Counter()
for b in named + sorted(tr):
    d = by[b].get("D")
    if not d or d.get("status") != "ok":
        out.append("%s D not ok" % b); continue
    line = "%-30s D %7.1f w%3d c%.2f" % (b[:30], d["kept_mm"], d["wires"], d["coverage"] or 0)
    for a in ["D"] + AR:
        r = by[b].get(a)
        if not r or r.get("status") != "ok":
            bad[(a, (r or {}).get("status"))] += 1; continue
        cov[a].append(r["coverage"] or 0)
        if a == "D":
            continue
        reasons[a].update(r["reasons"])
        fol[a][0] += r.get("w_fol", 0); fol[a][1] += r.get("w_tot", 0)
        w = r["kept_mm"] >= 1.2 * d["kept_mm"] and r["kept_mm"] > d["kept_mm"] + 1 and r["wires"] >= d["wires"]
        win[a]["n" if b in named else "t"] += w
        line += " | %s %7.1f w%3d c%.2f v%d s%d %s" % (a, r["kept_mm"], r["wires"], r["coverage"] or 0, r["row_vias"], r["secs"], "WIN" if w else "")
    out.append(line)
for a in AR:
    out.append("arm %s: named %d/4  train %d/30  followed share %.2f" % (a, win[a]["n"], win[a]["t"], fol[a][0] / fol[a][1] if fol[a][1] else 0))
out.append("mean coverage: " + str({k: round(sum(v) / len(v), 3) for k, v in cov.items()}))
out.append("non-ok: %s" % dict(bad))
for a in AR:
    out.append("lay rejections arm %s: %s" % (a, dict(reasons[a])))
open("runs/builder/e338/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[-8:]))
