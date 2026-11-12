import json,sys
from pathlib import Path
E=Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
b=sys.argv[1]
for ln in (E/b/"s0/candidate.log").read_text(errors="replace").splitlines():
    if ln.startswith('{"router"'):
        j=json.loads(ln)
        for k,v in j.items():
            s=json.dumps(v)
            if k in("reroute","fallback","dangling","starved","legalize","own_finisher") or "p2" in s or "out" in k: print(k,s[:300])
