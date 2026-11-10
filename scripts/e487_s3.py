import json, math, sys, importlib.util
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); E = ROOT/"runs/builder/e487"
sp = importlib.util.spec_from_file_location("autopsy", ROOT/"tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"]=ap; sp.loader.exec_module(ap)
KKN = ["/Clocks & CRTC/KK0","/Clocks & CRTC/KK1","/Clocks & CRTC/KK2"]
def kk(p):
    b = ap.parse_board(p); n = b["nets"]
    segs = {(round(t[0],3),round(t[1],3),round(t[2],3),round(t[3],3)) for t in b["tracks"] if n[t[6]] in KKN}
    segs = {(min((s[0],s[1]),(s[2],s[3])),max((s[0],s[1]),(s[2],s[3]))) for s in segs}
    mm = sum(math.hypot(a[0]-c[0],a[1]-c[1]) for a,c in segs)
    v = len([x for x in b["vias"] if n[x[4]] in KKN])
    bs=ap._segs_by_net(b); sbs=sum(ap._side_by_side(bs.get(KKN[i]),bs.get(KKN[i+1])) for i in range(2))
    return dict(segs=len(segs), mm=round(mm,1), vias=v, sbs=round(sbs,1))
out={}
for a in "A A2 C".split():
    o,_ = json.JSONDecoder().raw_decode(open(E/a/"autopsy.json").read())
    out[a]=dict(opens=o["opens"],classes=o["classes"],vias=o["vias"]["ours"],final=kk(E/a/"routed.kicad_pcb"))
out["C"]["stages"]={f.name:kk(f) for f in sorted((E/"C/stages").glob("*.kicad_pcb"))}
out["A"]["stages"]={f.name:kk(f) for f in sorted((E/"A/stages").glob("*.kicad_pcb"))[:3]}
(E/"s3_data.json").write_text(json.dumps(out,indent=1))
print(json.dumps({k:{"opens":v["opens"],"final":v["final"]} for k,v in out.items()}))
for k,v in out["C"]["stages"].items(): print(k,v)
for k,v in out["A"]["stages"].items(): print("A",k,v)
