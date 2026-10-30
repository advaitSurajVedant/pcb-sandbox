import json
t=json.load(open('runs/builder/e241DE/trace.json'))
print(sum(x['laid'] for x in t['alone']),sum(x['laid'] for x in t['sequence']))
p=json.load(open('runs/builder/e241DE/plan/plan.json'))
print(type(p), list(p)[:10] if isinstance(p,dict) else len(p))
def show(o,d=0):
    if isinstance(o,dict):
        for k,v in list(o.items())[:8]:
            print(' '*d+str(k),type(v).__name__, (str(v)[:80] if not isinstance(v,(dict,list)) else len(v)))
show(p)
r=json.load(open('runs/builder/e241DE/plan/spine_report.json'));print(str(r)[:600])
