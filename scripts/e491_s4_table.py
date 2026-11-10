import json,sys
for a in ("P","C2"):
    t=open(f"runs/builder/e491/{a}/autopsy.json").read()
    d,_=json.JSONDecoder().raw_decode(t)
    flat={k:v for k,v in d.items() if not isinstance(v,(list,dict))}
    print(a,json.dumps(flat)[:700])
    for k,v in d.items():
        if isinstance(v,dict) and len(json.dumps(v))<300: print(" ",k,json.dumps(v))
