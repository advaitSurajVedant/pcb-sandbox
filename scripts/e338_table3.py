import json, collections
rows = [json.loads(l) for l in open("runs/builder/e338/step3/rows.jsonl")]
tr = {r[0] for r in json.load(open("runs/builder/e335/train30.json"))}
named = ["kitspace_Control_20Board", "srambo_1_srambo_1", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["arm"]] = r
out = []
# part A
tot = collections.defaultdict(lambda: collections.Counter())
for b in named + sorted(tr):
    for a in ("RA", "RX"):
        r = by[b].get(a)
        if r and r.get("status") == "ok":
            for k in ("tot_mm", "pad_mm", "edge_mm", "exact_mm", "sealed", "wires"):
                tot[a][k] += r[k]
    ra, rx = by[b].get("RA", {}), by[b].get("RX", {})
    if ra.get("status") == "ok" and rx.get("status") == "ok":
        out.append("A %-28s des %7.0f mm blocked %5.1f%% -> exact-map %5.1f%% | sealed %d->%d" % (
            b[:28], ra["tot_mm"], 100 * ra["pad_mm"] / max(ra["tot_mm"], 1), 100 * rx["pad_mm"] / max(rx["tot_mm"], 1), ra["sealed"], rx["sealed"]))
for a in ("RA", "RX"):
    t = tot[a]
    out.append("A TOTAL %s: des %.0f mm, blocked pad %.1f%% edge %.1f%% exact-violation %.2f%%, sealed wires %d of %d" % (
        a, t["tot_mm"], 100 * t["pad_mm"] / t["tot_mm"], 100 * t["edge_mm"] / t["tot_mm"], 100 * t["exact_mm"] / t["tot_mm"], t["sealed"], t["wires"]))
AR = ["W", "DX", "WX"]
win = {a: [0, 0] for a in AR}
cov = collections.defaultdict(list)
kept = collections.defaultdict(float)
wires = collections.Counter()
vias = collections.Counter()
secs = collections.Counter()
clre = collections.Counter()
reasons = {a: collections.Counter() for a in ["D"] + AR}
bad = collections.Counter()
for b in named + sorted(tr):
    d = by[b].get("D")
    if not d or d.get("status") != "ok":
        out.append("%s D not ok" % b); continue
    line = "%-28s D %7.1f w%3d c%.2f" % (b[:28], d["kept_mm"], d["wires"], d["coverage"] or 0)
    for a in ["D"] + AR:
        r = by[b].get(a)
        if not r or r.get("status") != "ok":
            bad[(a, (r or {}).get("status"))] += 1; continue
        cov[a].append(r["coverage"] or 0); kept[a] += r["kept_mm"]; wires[a] += r["wires"]; vias[a] += r["row_vias"]
        secs[a] += r["secs"]; clre[a] += max(r.get("clr_errs", 0), 0); reasons[a].update(r["reasons"])
        if a == "D":
            continue
        w = r["kept_mm"] >= 1.2 * d["kept_mm"] and r["kept_mm"] > d["kept_mm"] + 1 and r["wires"] >= d["wires"] and r.get("clr_errs", 0) == 0
        win[a][0 if b in named else 1] += w
        line += " | %s %7.1f w%3d c%.2f%s" % (a, r["kept_mm"], r["wires"], r["coverage"] or 0, " WIN" if w else "")
    out.append(line)
for a in ["D"] + AR:
    out.append("arm %s: mean cov %.3f kept %.0f mm planned wires %d row vias %d clr errs %d secs %.0f%s" % (
        a, sum(cov[a]) / max(len(cov[a]), 1), kept[a], wires[a], vias[a], clre[a], secs[a], "  wins named %d/4 train %d/30" % tuple(win[a]) if a in win else ""))
    out.append("   rejections: %s" % dict(reasons[a]))
out.append("non-ok: %s" % dict(bad))
open("runs/builder/e338/step3/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[-14:]))
