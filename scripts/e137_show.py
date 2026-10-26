import json, sys
d = json.load(open("runs/builder/e137/%s.json" % sys.argv[1]))
for r in d["rows"]:
    f = r["fail"]
    print(r["net"][:14], "win", len(r["win"]), "laid", r["laid"], "/", r["total"], "orc", r["oracle"]["seg"], r["oracle"]["via"],
          "worst", r["worst"], "FAIL" if f else "", (f["net"][:14], f["reach"], f["a"][:2], f["b"][:2]) if f else "")
