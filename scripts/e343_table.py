"""E343 table: python3 scripts/e343_table.py -> runs/builder/e343/table.txt + causes.txt"""
import json, collections
rows = [json.loads(l) for l in open("runs/builder/e343/rows.jsonl")]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["arm"]] = r
ARMS = ["S0", "S", "R0", "R", "F0", "F"]
cov = {a: [] for a in ARMS}
tot = {a: collections.Counter() for a in ARMS}
bad = collections.Counter()
out = []
for b in sorted(by):
    line = "%-28s" % b[:28]
    for a in ARMS:
        r = by[b].get(a)
        if not r or r.get("status") != "ok":
            bad[(a, (r or {}).get("status"))] += 1; line += " | %s --" % a; continue
        cov[a].append(r["coverage"] or 0)
        t = tot[a]
        t["wires"] += r["wires"]; t["clr"] += max(r.get("clr_errs", 0), 0)
        e = r.get("e340") or {}
        t["pad"] += e.get("pad", 0)
        for k, v in (e.get("causes") or {}).items():
            t["c_" + k] += v
        line += " | %s %.2f" % (a, r["coverage"] or 0)
    out.append(line)
for a in ARMS:
    t = tot[a]; n = max(len(cov[a]), 1)
    out.append("arm %-2s boards %d mean cov %.3f planned wires %d clr errs %d pad stops %d causes %s" % (
        a, len(cov[a]), sum(cov[a]) / n, t["wires"], t["clr"], t["pad"], {k[2:]: v for k, v in t.items() if k.startswith("c_")}))
m = {a: sum(cov[a]) / max(len(cov[a]), 1) for a in ARMS}
out.append("F-S without fix %.3f, with fix %.3f" % (m["F0"] - m["S0"], m["F"] - m["S"]))
out.append("coverage > 1: " + ", ".join("%s %s %.2f" % (b, a, by[b][a]["coverage"]) for b in by for a in ARMS if by[b].get(a, {}).get("coverage") and by[b][a]["coverage"] > 1))
out.append("bad: %s" % dict(bad))
open("runs/builder/e343/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[-14:]))
