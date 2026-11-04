import json, collections
rows = [json.loads(l) for l in open("runs/builder/e340/rows.jsonl")]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["arm"]] = r
out = []
tot = {a: collections.Counter() for a in "SRF"}
cov = {a: [] for a in "SRF"}
bad = collections.Counter()
for b in sorted(by):
    line = "%-30s" % b[:30]
    for a in "SRF":
        r = by[b].get(a)
        if not r or r.get("status") != "ok":
            bad[(a, (r or {}).get("status"))] += 1; line += " | %s --" % a; continue
        cov[a].append(r["coverage"] or 0)
        t = tot[a]
        t["wires"] += r["wires"]; t["kept"] += r["kept_mm"]; t["clr"] += max(r.get("clr_errs", 0), 0)
        e = r.get("e340") or {}
        for k, v in (e.get("by_kind") or {}).items():
            t["stop_" + k] += v
        for k in ("pad", "pad_near", "pad_shallow", "pad_both"):
            t[k] += e.get(k, 0)
        for k, v in r["reasons"].items():
            if k.startswith("E340_"):
                t[k] += v
        line += " | %s c%.2f w%3d" % (a, r["coverage"] or 0, r["wires"])
    out.append(line)
for a in "SRF":
    t = tot[a]
    n = max(len(cov[a]), 1)
    out.append("arm %s: boards %d mean cov %.3f planned wires %d kept %.0f mm clr errs %d" % (a, len(cov[a]), sum(cov[a]) / n, t["wires"], t["kept"], t["clr"]))
    out.append("   stops: pad %d acc %d lane %d | no-design/multivia/F-nosearch/via: %s" % (
        t["pad"], t["stop_acc"], t["stop_lane"], {k[5:]: v for k, v in t.items() if k.startswith("E340_")}))
    p = max(t["pad"], 1)
    out.append("   pad stops: within 3 mm of a pin row %.1f%%, under one grid cell (0.25 mm) deep %.1f%%, both %.1f%%" % (100 * t["pad_near"] / p, 100 * t["pad_shallow"] / p, 100 * t["pad_both"] / p))
S, R, F = (sum(cov[a]) / max(len(cov[a]), 1) for a in "SRF")
if R < .35:
    why = "R<.35: order or clearance to laid wires"
elif R >= .5 and F >= S + .05:
    why = "R>=.50 and F>=S+.05: search loses it in the pin field"
elif R >= .5:
    why = "R>=.50, F<S+.05: open field"
else:
    why = "R in .35-.50: between bars"
out.append("reading: S %.3f R %.3f F %.3f -> %s" % (S, R, F, why))
out.append("non-ok: %s" % dict(bad))
open("runs/builder/e340/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[-13:]))
