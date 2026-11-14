import json,sys
f="runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/candidate.log"
for l in open(f):
    if l.startswith("{"):
        d=json.loads(l)
        for k in ("freerouting_cap_s","job_timeout_s","freerouting_exit","fallback_start_s","fallback_s","total_s"): print(k,d.get(k))
        for k in ("reroute","fallback","e190","pour"):
            v=d.get(k)
            if isinstance(v,dict): print(k,{a:b for a,b in v.items() if not isinstance(b,(list,dict))})
        break
