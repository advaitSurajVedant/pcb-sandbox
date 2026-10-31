import json, glob, os
O = "runs/builder/e285/"
rows = []
deleted = []
for f in sorted(glob.glob(O + "labels/*.json")):
    try:
        j = json.load(open(f))
    except Exception:
        os.remove(f)
        deleted.append(f)
        continue
    e = j.get("error")
    if e and e.startswith("timeout/launch"):
        os.remove(f)
        deleted.append(f)
        continue
    b = j.get("bundles", [])
    rows.append({"board": j["board"], "bundles": len(b), "lanes": sum(1 for x in b if x["lanes"]),
                 "marked": sum(x["marked"] for x in b), "off_s": j.get("off_s"), "error": e,
                 "mm": sum(x["mm"] for x in b), "mmark": sum(x["mm"] for x in b if x["marked"])})
json.dump(rows, open(O + "labels_summary.json", "w"))
nb = sum(r["bundles"] for r in rows)
m = sum(r["marked"] for r in rows)
mm = sum(r["mm"] for r in rows)
print(json.dumps(dict(deleted=len(deleted), boards=len(rows), errors=sum(1 for r in rows if r["error"]),
                      with_bundles=sum(1 for r in rows if r["bundles"]), bundles=nb, marked=m,
                      boards_marked=[r["board"] for r in rows if r["marked"]],
                      pct=round(100 * m / max(nb, 1), 2), mm_share=round(sum(r["mmark"] for r in rows) / max(mm, 1), 3))))
