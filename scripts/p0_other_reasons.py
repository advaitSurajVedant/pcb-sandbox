import json
for l in open("runs/builder/p0-ref-split/rows.jsonl"):
    r = json.loads(l)
    o = [x[:90] for x in r["reasons"] if " overlaps " not in x]
    if o or r["outside"] or r["keepout_hits"]:
        print(r["board"][:22], o[:3], len(r["outside"]), r["keepout_hits"])
