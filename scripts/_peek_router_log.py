import json,sys
p=sys.argv[1]
d=json.loads(open(p).read().strip().split("\n")[0])
def sh(v,depth=0):
    if isinstance(v,dict) and depth<2: return {k:sh(x,depth+1) for k,x in v.items()}
    if isinstance(v,list): return "list%d"%len(v)
    return v if not isinstance(v,dict) else "{..}"
s=json.dumps(sh(d))
print(s[:2500])
