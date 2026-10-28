import json

for r in json.load(open("runs/builder/e195/table.json"))["rows"]:
    k = {}
    for n in ("v40", "plan"):
        if "T1" in r.get(n, {}):
            k[n] = (r[n]["T1"], -(r[n]["T2"] or 0), r[n]["T3"])
    best = None
    for n in ("v40", "plan"):
        if n in k and (best is None or k[n] < k[best]):
            best = n
    print(r["board"][9:30], best, [(n, k[n][0], round(-k[n][1], 4), k[n][2]) for n in k], "old", r["pick"])
