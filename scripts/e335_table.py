import json, collections
rows = [json.loads(l) for l in open("runs/builder/e335/rows.jsonl")]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["variant"]] = r
NAMED = ["kitspace_Control_20Board", "srambo_1_srambo_1", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
bad = [(r["board"], r["variant"], r["status"]) for r in rows if r["status"] != "ok"]
out, head = [], {"flip": 0, "seed": 0}
kind_gain = collections.defaultdict(list)
cov = collections.defaultdict(list)
for b, vs in by.items():
    d = vs.get("default")
    if not d or d["status"] != "ok":
        out.append((b, None)); continue
    best = d; bv = "default"
    for v, r in vs.items():
        if r["status"] == "ok":
            cov[v[:4]].append(r["coverage"] or 0)
            k = r["kept_mm"] / d["kept_mm"] - 1 if d["kept_mm"] else 0
            if r["wires"] >= d["wires"]:
                kind_gain[v[:4]].append(k)
            if r["wires"] >= d["wires"] and r["kept_mm"] > best["kept_mm"]:
                best, bv = r, v
    g = best["kept_mm"] / d["kept_mm"] - 1 if d["kept_mm"] else (9.9 if best["kept_mm"] > 0 else 0)
    cr = [r["coverage"] for r in vs.values() if r["status"] == "ok" and r["coverage"] is not None]
    out.append((b, dict(d=d["kept_mm"], dm=d["designer_mm"], best=best["kept_mm"], bv=bv, g=g, cmin=min(cr) if cr else None, cmax=max(cr) if cr else None)))
hd = {"named": 0, "train": 0}
lines = []
for b, o in sorted(out, key=lambda x: (x[0] not in NAMED, x[0])):
    if not o:
        lines.append(b[:28] + " no default"); continue
    hit = o["g"] >= 0.2
    if hit:
        hd["named" if b in NAMED else "train"] += 1
    lines.append("%-28s def %7.1f/%7.1f best %7.1f %-7s %+5.0f%% cov %s-%s%s" % (b[:28], o["d"], o["dm"], o["best"], o["bv"], 100 * o["g"], o["cmin"], o["cmax"], " *" if hit else ""))
open("runs/builder/e335/table.txt", "w").write("\n".join(lines))
print("\n".join(lines[:4]))
print("headroom named", hd["named"], "of 4; train", hd["train"], "of", len(out) - 4, "; nonok", len(bad), bad[:3])
print("mean gain by kind", {k: round(sum(v) / len(v), 3) for k, v in kind_gain.items()})
print("mean coverage by kind", {k: round(sum(v) / len(v), 3) for k, v in cov.items()})
