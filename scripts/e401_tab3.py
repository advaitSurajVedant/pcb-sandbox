import json
s=json.load(open("runs/builder/e401/s3.json"))
S=B=A=0;whole=clean=gain=0
L=["| square | S | B | A | left open | score b->a | whole+clean |","|---|---|---|---|---|---|---|"]
import glob
for k,v in s.items():
    r=json.load(open(f"runs/builder/e401/own/{k}.json"))[0]
    c=[v.get(x,0) for x in "SBA"]
    S+=c[0];B+=c[1];A+=c[2]
    w=bool(r.get("whole")); cl=w and not r.get("new_drc") and sum(c)==0
    whole+=w;clean+=cl
    sc=r.get("score") or [0,0]
    g=cl and sc[1]-sc[0]>=.05; gain+=g
    L.append(f"| {k} | {c[0]} | {c[1]} | {c[2]} | {r.get('left_open')} | {sc} | {w}/{cl} |")
L.append(f"\nS={S} B={B} A={A}; whole {whole}/12; whole+clean {clean}/12; gain>=.05 {gain}")
open("runs/builder/e401/s3_table.md","w").write("\n".join(L)+"\n")
print("\n".join(L))
