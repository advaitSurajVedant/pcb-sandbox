import json,os,collections
for r in ["human-place-v1-check2a","grid-place-v1-check2b","placement-v1-check2b","placement-v2-place-v1-draft"]:
    d=f"runs/eval/{r}/place-v1"
    p=f"{d}/rows.jsonl"
    rows=[json.loads(l) for l in open(p)] if os.path.exists(p) else []
    print(r,"rows",len(rows))
    if rows and r.startswith("human"): print(json.dumps(rows[0])[:900])
    for x in rows[:0]: pass
    c=collections.Counter()
    for x in rows:
        b=x.get("board") or x.get("name")
        c[os.path.exists(f"{d}/{b}/placed.kicad_pcb")]+=1
    print(" placed exists",dict(c))
    print(" dirs",[f for f in os.listdir(d) if os.path.isdir(f"{d}/{f}")][:6])
