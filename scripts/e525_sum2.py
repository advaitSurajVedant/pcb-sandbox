import csv, collections
rows = list(csv.DictReader(open("runs/builder/e525/trace.csv")))
per = collections.defaultdict(dict)
for r in rows:
    per[(r["seed"], r["net"], r["a"])][r["stage"]] = r
c = collections.Counter()
for k, st in per.items():
    imp = st["import"]["open"]
    closed_at = [s for s, x in st.items() if x["open"] == "0"]
    c[(k[0], "open@import" if imp == "1" else "routed@import", "closed later" if closed_at else "never closed")] += 1
for k, v in sorted(c.items()):
    print(k, v)
