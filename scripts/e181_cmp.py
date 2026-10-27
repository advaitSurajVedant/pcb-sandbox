import json
b="pcbench__74Logic_SA_ADC_SA-ADC"
A=json.load(open(f"runs/e143/e176-e161/{b}/log.json"))
import glob
c=glob.glob(f"runs/autopsy/fr-keepout@v40-e13-c1/dev-v2-rs2/{b}/*")
print(c[:10])
for p in glob.glob(f"runs/structure-freeze/dev-v2-rs2/{b}/log.json")+glob.glob(f"runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/{b}/s0/log.json"):
    B=json.load(open(p)); print(p)
    for k in sorted(set(A)|set(B)):
        if k in("fr_final","legalize","starved","fallback","dangling","stub","stitch","reroute","fr_ripup"): continue
        if A.get(k)!=B.get(k): print(k,"| rerun:",str(A.get(k))[:120],"| ref:",str(B.get(k))[:120])
