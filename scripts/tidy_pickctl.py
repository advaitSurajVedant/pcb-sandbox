import json,sys
sys.path.insert(0,".")
from router.fr_keepout import regions
R=[f"runs/eval/fr-keepout@v37-e10-r{i}/dev-v2-rs2" for i in (1,2,3)]
def clean(t): return t["T2_legal_completion"] and t["T1_shorts"]==0 and t["T3_drc_errors"]==0 and t["T0_integrity_ok"]
ok=None
for rd in R:
    s={}
    for ln in open(rd+"/results.jsonl"):
        r=json.loads(ln); s[r["board"]]=clean(r["tiers"]) if r.get("tiers") else False
    ok=s if ok is None else {b:ok[b] and s.get(b) for b in ok}
out=[]
for b,v in ok.items():
    if not v: continue
    n=regions.pad_dump(f"{R[0]}/{b}/s0/input.kicad_pcb")["pads"]
    if 121<=n<=250: out.append((n,b))
print(sorted(out)[:6])
