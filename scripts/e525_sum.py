import csv, json, collections
rows = list(csv.DictReader(open("runs/builder/e525/trace.csv")))
meta = json.load(open("runs/builder/e525/meta.json"))
per = collections.defaultdict(dict)
for r in rows:
    per[(r["seed"], r["net"], r["a"])][r["stage"]] = r
for s, m in meta.items():
    print("seed", s, {k: m[k] for k in ("budget_s", "freerouting_cap_s", "freerouting_exit", "fallback_start_s", "total_s", "trunk_wires")}, m["retry"])
    print("  fr_final", m["fr_final"], "opens(all,wires)", m["opens_by_stage"]["import"], m["opens_by_stage"]["last_pass"])
cnt = collections.Counter()
for (s, net, a), st in sorted(per.items()):
    imp = st["import"]
    first = next((x for x in st.values() if x["open"] == 0), None)
    cnt[(imp["open"], imp["cls"])] += 1
    print(s, net, "len", imp["length"], "import:", imp["cls"] or "routed", "| blockers@import:", imp["blockers"][:60])
print(dict(cnt))
