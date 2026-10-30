import json, collections, sys
r = json.load(open("runs/builder/e237/trace.json" if len(sys.argv) < 2 else sys.argv[1]))
for m in r:
    st = r[m]
    print(m, sum(x["laid"] for x in st), "of", len(st))
    cnt = collections.Counter()
    for x in st:
        if x["laid"]:
            continue
        f = x["fails"][0] if x["fails"] else None
        db = x["designer_block"]
        cnt[(str(f[1:3]) if f and f[1] != "illegal" else (f[1] if f else "none"), (db or {}).get("what"))] += 1
    for k, v in cnt.most_common(12): print("  ", v, k)
    for x in st:
        if not x["laid"]:
            db = x["designer_block"] or {}
            print("   ", x["net"], x["bundle"], str(x["fails"][0][1:3])[:50] if x["fails"] else "", db.get("detail", db.get("what")), db.get("at"), db.get("gap"))
