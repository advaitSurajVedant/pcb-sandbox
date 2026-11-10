import json,sys
t=open(sys.argv[1]).read()
o,i=json.JSONDecoder().raw_decode(t)
print(len(t),i,list(o)[:30])
for k,v in o.items():
    if isinstance(v,list) and v: print(k,len(v),json.dumps(v[0])[:300])
    elif not isinstance(v,(list,dict)): print(k,v)
    elif isinstance(v,dict): print(k,list(v)[:12])
