import sys,json
sys.path.insert(0,'router/core'); sys.path.insert(0,'router/escape')
import ribbons as R, math
p=json.load(open('runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB/plan.json'))
i=int(sys.argv[1]); bd=p['bundles'][i]; n=bd['wires']
ea,eb=bd['ends_a'],bd['ends_b']
ca=(sum(e[0] for e in ea)/n,sum(e[1] for e in ea)/n); cb=(sum(e[0] for e in eb)/n,sum(e[1] for e in eb)/n)
raw=R.build_poly(bd,ca,cb,p['grid']); print([tuple(round(v,2) for v in q) for q in raw[:5]])
raw=R.escape(raw,ea); print([tuple(round(v,2) for v in q) for q in raw[:5]])
print([tuple(round(v,2) for v in q) for q in R.clean(raw)[:5]])
