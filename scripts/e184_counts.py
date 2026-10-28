import sys, json
sys.path.insert(0,'scripts'); import e167_train as T
for d in ("runs/builder/e167/rows","runs/builder/e184/rows"):
    rows=T.load_rows(d); b={}
    for r in rows:
        x=b.setdefault(r["board"],[0,0]); x[0]+=1; x[1]+= r["label"]=="open_via"
    print(d,"boards",len(b),"rows",len(rows),"viaopen",sum(v[1] for v in b.values()))
    if "184" in d: print(b)
