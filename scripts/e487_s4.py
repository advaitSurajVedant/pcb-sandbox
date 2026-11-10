import json, math, sys, importlib.util, collections
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); E = ROOT/"runs/builder/e487"; E5 = ROOT/"runs/builder/e485"
sp = importlib.util.spec_from_file_location("autopsy", ROOT/"tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"]=ap; sp.loader.exec_module(ap)
KKN = {"/Clocks & CRTC/KK0","/Clocks & CRTC/KK1","/Clocks & CRTC/KK2"}
arms = {"A":E/"A","A2":E/"A2","C":E/"C","B5":E5/"B"}
res = {}
for a,d in arms.items():
    r = ap.autopsy(d/"routed.kicad_pcb", d/"input.kicad_pcb", kicad=True, crossings_budget=0)
    res[a] = r
    print(a, r["opens"], r["classes"], len(r["list"]), flush=True)
bc = ap.parse_board(E/"C/routed.kicad_pcb"); n=bc["nets"]
kt = [t for t in bc["tracks"] if n[t[6]] in KKN]
bb = (min(min(t[0],t[2]) for t in kt), min(min(t[1],t[3]) for t in kt), max(max(t[0],t[2]) for t in kt), max(max(t[1],t[3]) for t in kt))
def segbox_dist(a, b, bx, step=0.25):
    L = math.hypot(b[0]-a[0], b[1]-a[1]); k = max(1,int(L/step)); best=1e9
    for i in range(k+1):
        x=a[0]+(b[0]-a[0])*i/k; y=a[1]+(b[1]-a[1])*i/k
        dx=max(bx[0]-x,0,x-bx[2]); dy=max(bx[1]-y,0,y-bx[3]); best=min(best,math.hypot(dx,dy))
    return best
rows = {}
for a in ("A","A2","C"):
    rr=[]
    for o in res[a]["list"]:
        dist = segbox_dist(o["a"],o["b"],bb)
        rr.append(dict(net=o["net"],a=o["a"],b=o["b"],cls=o["class"],kk=o["net"] in KKN,dist_to_kk_bbox=round(dist,2),near=dist<=2.0,blockers=o["blockers"]))
    rows[a]=rr
summ = {a:dict(opens=len(r), nonKK=sum(1 for x in r if not x["kk"]), kk=sum(1 for x in r if x["kk"]),
    nonKK_by_cls=dict(collections.Counter(x["cls"] for x in r if not x["kk"])), near=sum(1 for x in r if x["near"]), far=sum(1 for x in r if not x["near"]),
    nets=len({x["net"] for x in r})) for a,r in rows.items()}
sets = {a:{x["net"] for x in r} for a,r in rows.items()}
summ["common_A_A2_nets"]=len(sets["A"]&sets["A2"]); summ["C_nets_also_in_A"]=len(sets["C"]&sets["A"]); summ["C_only_vs_A_and_A2"]=sorted(sets["C"]-sets["A"]-sets["A2"])
cross = set(open(E/"crossers_C.txt").read().split())
def vias(a):
    b=ap.parse_board(arms[a]/"routed.kicad_pcb"); return [(v[0],v[1],b["nets"][v[4]]) for v in b["vias"]]
vc = {}; cn = {}
for a in ("A","A2","C"):
    vs = vias(a); cn[a]=collections.Counter(v[2] for v in vs)
    vc[a]=dict(total=len(vs), kk=sum(1 for v in vs if v[2] in KKN), crosser_nets=sum(1 for v in vs if v[2] in cross),
      other=sum(1 for v in vs if v[2] not in KKN and v[2] not in cross),
      near_kk=sum(1 for v in vs if v[2] not in KKN and bb[0]-2<=v[0]<=bb[2]+2 and bb[1]-2<=v[1]<=bb[3]+2))
summ["vias"]=vc
delta={k:cn["C"][k]-(cn["A"][k]+cn["A2"][k])/2 for k in set(cn["C"])|set(cn["A"])|set(cn["A2"])}
summ["via_delta_top"]=[(k,round(v,1)) for k,v in sorted(delta.items(), key=lambda kv:-kv[1])[:10]]
summ["via_delta_pos_sum"]=round(sum(v for v in delta.values() if v>0),1); summ["via_delta_neg_sum"]=round(sum(v for v in delta.values() if v<0),1)
summ["via_delta_in_crossers"]=round(sum(v for k,v in delta.items() if k in cross),1)
summ["kk_bbox"]=[round(x,1) for x in bb]
# item 5
vB = [o for o in res["B5"]["list"] if o["class"]=="via"]
viaA = collections.Counter(o["net"] for r in ("A","A2") for o in res[r]["list"] if o["class"]=="via")
des = sorted((E/"C/stages").glob("*import*.kicad_pcb"))[0]
bdes = ap.parse_board(des)
dk=[t for t in bdes["tracks"] if bdes["nets"][t[6]] in KKN]
dkv=[v for v in bdes["vias"] if bdes["nets"][v[4]] in KKN]
bB_b = ap.parse_board(arms["B5"]/"routed.kicad_pcb")
ourkk=[t for t in bB_b["tracks"] if bB_b["nets"][t[6]] in KKN]
def ccw(p,q,r): return (r[1]-p[1])*(q[0]-p[0])-(q[1]-p[1])*(r[0]-p[0])
def inter(p,q,r,s): return ccw(p,r,s)*ccw(q,r,s)<0 and ccw(p,q,r)*ccw(p,q,s)<0
def isect(p,q,r,s):
    d=(q[0]-p[0])*(s[1]-r[1])-(q[1]-p[1])*(s[0]-r[0]); t=((r[0]-p[0])*(s[1]-r[1])-(r[1]-p[1])*(s[0]-r[0]))/d
    return (p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]))
LN=lambda i:bdes["layers"][i] if i<len(bdes["layers"]) else str(i)
item5=[]
for o in vB:
    p,q=tuple(o["a"]),tuple(o["b"])
    hits=[t for t in ourkk if inter(p,q,(t[0],t[1]),(t[2],t[3]))]
    ent=dict(net=o["net"],in_A_via_opens=viaA.get(o["net"],0),our_bus_crossings=len(hits))
    if hits:
        t0=hits[0]; x,y=isect(p,q,(t0[0],t0[1]),(t0[2],t0[3])); ent["at"]=[round(x,1),round(y,1)]
        dd=[(ap._pt_seg(x,y,(t[0],t[1],t[2],t[3])),t) for t in dk]
        d0,t=min(dd,key=lambda z:z[0])
        ent["designer_dist"]=round(d0,2); ent["designer_layer"]=LN(t[5])
        ent["our_layer_at_cross"]=sorted({LN(h[5]) for h in hits})
        ent["designer_via_within_5mm"]=any(math.hypot(v[0]-x,v[1]-y)<=5 for v in dkv)
        ent["designer_layers_within_5mm"]=sorted({LN(t[5]) for _,t in dd if _<=5})
    item5.append(ent)
summ["item5_B_via_opens"]=len(vB); summ["item5"]=item5
(E/"s4_rows.json").write_text(json.dumps(dict(rows=rows,summary=summ),indent=1,default=str))
print(json.dumps({k:v for k,v in summ.items() if k!="item5"},default=str)[:3500])
print(json.dumps(item5,default=str)[:3500])
