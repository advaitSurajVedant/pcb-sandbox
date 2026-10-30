"""E250 step 2 Part A table. usage: e250_tablea.py [report.json]"""
import collections
import json
import sys

D = "runs/builder/e250/DE/"
rep = json.load(open(D + (sys.argv[1] if len(sys.argv) > 1 else "literal_report.json")))["bundles"]
pl = json.load(open(D + "plan/plan.json"))["bundles"]
grp = collections.Counter(b["bundle"] for b in pl)
rows = []
for i, (b, r) in enumerate(zip(pl, rep)):
    f = r["fails"][0][2] if r["fails"] and len(r["fails"][0]) > 2 else ""
    cls = "bus%s(n=%d)" % (b["bundle"], grp[b["bundle"]]) if grp[b["bundle"]] > 1 else "single"
    rows.append(dict(i=i, net=b["nets"][0], cls=cls, planned=b["plan"] is not None and bool(b.get("dpts")), laid=r["laid"], why=f[:90]))
json.dump(rows, open("runs/builder/e250/tableA.json", "w"), indent=0)
c = collections.Counter((x["cls"], x["planned"], x["laid"]) for x in rows)
for k, v in sorted(c.items(), key=str):
    print(k, v)
for x in rows:
    if not x["laid"]:
        print(x["i"], x["net"], x["cls"], x["planned"], x["why"])
