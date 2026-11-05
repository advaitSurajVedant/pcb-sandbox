import json, glob, re, pcbnew, os
def norm(l): return "F.Cu" if l.startswith("F") else "B.Cu" if l.startswith("B") else l
out=[]
for b in sorted(glob.glob("runs/builder/e358/*/r*")):
    short=b.split("/")[3]
    if "karabas" in short and b.endswith("r1"): continue
    plan=json.load(open("router/e358/%s/plan.json"%short))
    lg=json.load(open(b+"/log.json")) if os.path.exists(b+"/log.json") else {}
    s=json.dumps(lg)
    m=re.findall(r'"nets_(?:planned|enforced)": \d+',s)
    dsn=glob.glob(b+"/fr-work/*.dsn")
    nuse=sum(open(d).read().count("use_layer") for d in dsn)
    bd=pcbnew.LoadBoard(b+"/routed.kicad_pcb")
    L={};V={}
    for t in bd.GetTracks():
        n=t.GetNetname()
        if t.GetClass()=="PCB_VIA": V[n]=V.get(n,0)+1; continue
        l=norm(bd.GetLayerName(t.GetLayer()))
        if l in("F.Cu","B.Cu"): L.setdefault(n,{}); L[n][l]=L[n].get(l,0)+t.GetLength()/1e6
    kept=0;rows=[]
    for n,l in plan.items():
        d=L.get(n,{}); tot=sum(d.values()); sh=d.get(l,0)/tot if tot else None
        if sh is not None and sh>=.8: kept+=1
        rows.append("  %-14s plan %s share %s vias %d mm %.0f"%(n[:14],l[0],"-" if sh is None else "%.2f"%sh,V.get(n,0),tot))
    out.append("%s %s: %s use_layer_in_dsn=%d kept(>=.8) %d/%d"%(short[:10],b[-2:],m,nuse,kept,len(plan)))
    out+=rows
open("runs/builder/e361/table.txt","w").write("\n".join(out)+"\n")
print("\n".join(l for l in out if not l.startswith("  ")))
