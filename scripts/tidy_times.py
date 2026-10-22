import json,glob,re
r=[]
for f in glob.glob("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2/*/s0/candidate.log"):
    t=open(f,errors="replace").read()
    m=re.findall(r'"total_s": ([0-9.]+)',t)
    r.append((float(m[-1]) if m else -1,f.split("pcbench__")[1].split("/")[0]))
r.sort(); print(len(r)); print(r[:3],r[-8:])
