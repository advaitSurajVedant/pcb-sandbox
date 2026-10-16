import json

S = None
for r in (1, 2, 3):
    d = json.load(open("runs/eval/fr-keepout@v25-e9-r%d/dev-v2-rs/summary.json" % r))
    c = set()
    for x in d["rows"]:
        if (x.get("tiers") or {}).get("clean_pass"):
            c.add(x["board"])
    S = c if S is None else (S & c)
print(len(S))
d = json.load(open("runs/eval/fr-keepout@v25-e9-r1/dev-v2-rs/summary.json"))
for x in d["rows"]:
    if x["board"] in S:
        print(x["board"], x["tiers"]["detail"]["required"], round(x["runtime_s"]))
