import json, importlib.util
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sp.loader.exec_module(A)
P = json.load(open("runs/builder/e074/route17p.json"))["rows"]
B = {r["board"]: r for r in json.load(open("runs/builder/e074/route17b.json"))["rows"]}
out = []
for r in P:
    b = r["board"]
    q = B.get(b, {})
    row = {"board": b, "v40": r["opens_v40"], "prior": r["opens"], "plain": q.get("opens"),
           "clean_prior": r["opens"] == 0 and r["errors"] == 0,
           "clean_plain": q.get("opens") == 0 and q.get("errors") == 0,
           "shorts": r["shorts"], "clr": r["clearance"],
           "bundles": str(r["bundles_laid"]) + "/" + str(r["bundles"])}
    for tag, d in (("prior", "route17p"), ("plain", "route17b")):
        try:
            base = "runs/builder/e074/" + d + "/" + b
            x = A.autopsy(base + "/out.kicad_pcb", base + "/input.kicad_pcb")
            row["partial_" + tag] = x["live"]["score"]
            row["conns"] = x["live"]["connections"]
        except Exception as e:
            row["partial_" + tag] = None
            row["err"] = str(e)[:80]
    out.append(row)


def tot(k):
    return sum(x[k] or 0 for x in out)


s = {"opens_prior": tot("prior"), "opens_plain": tot("plain"), "opens_v40": tot("v40"),
     "clean_prior": [x["board"] for x in out if x["clean_prior"]],
     "clean_plain": [x["board"] for x in out if x["clean_plain"]],
     "partial_prior_mean": round(sum(x["partial_prior"] or 0 for x in out) / len(out), 4),
     "partial_plain_mean": round(sum(x["partial_plain"] or 0 for x in out) / len(out), 4)}
json.dump({"summary": s, "rows": out}, open("runs/builder/e076/c/read.json", "w"), indent=1)
print(json.dumps(s))
