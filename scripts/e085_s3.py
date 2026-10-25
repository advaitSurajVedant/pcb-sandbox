"""E085 step 3 summary: per board per run, opens after the finisher, shorts, DRC. Writes runs/builder/e085/s3.json."""
import json

rows = [json.loads(line) for line in open("runs/builder/e085/rows.jsonl")]
out, clean = {}, {}
for r in rows:
    b = r["board"].replace("pcbench__", "")
    ok = r["opens_after"] == 0 and not r["shorts"] and not r["drc_errors"]
    out.setdefault(b, {})[r["run"]] = dict(opens=[r["opens_before"], r["opens_after"]], classes=r["classes_after"],
                                           shorts=r["shorts"], drc=r["drc_errors"], clean=ok, err=r["err"])
    if ok:
        clean[b] = clean.get(b, 0) + 1
json.dump(dict(boards=out, clean_runs=clean), open("runs/builder/e085/s3.json", "w"), indent=1, default=str)
print("rows", len(rows), "clean runs per board", clean)
for b, v in out.items():
    print(b[:28], {k: (x["opens"], x["shorts"], x["drc"]) for k, x in sorted(v.items())})
