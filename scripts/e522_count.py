import json, collections, re
from pathlib import Path
import pcbnew
A=Path("runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2")
E=Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
def L(p):
    c=collections.Counter()
    for t in pcbnew.LoadBoard(str(p)).GetTracks():
        if t.GetClass()=="PCB_TRACK": c[t.GetNetname()]+=t.GetLength()/1e6
    return c
rows=[];out={}
for f in sorted(A.glob("*.json")):
    d=json.load(open(f)); b=f.stem
    if d.get("clean") or not d.get("list"): continue
    s=E/b
    for sd in sorted(s.glob("s*")):
        fw=sd/"fr-work"
        cands=sorted([p for p in list(fw.glob("p2-out-*.kicad_pcb"))+[fw/"board.kicad_pcb"] if p.exists()],key=lambda p:p.stat().st_mtime)
        j={}
        for ln in (sd/"candidate.log").read_text(errors="replace").splitlines():
            if ln.startswith('{"router"'): j=json.loads(ln)
        last=cands[-1]
        fr=L(last); allfr=[L(p) for p in cands]; fin=L(sd/"routed.kicad_pcb")
        cnt=collections.Counter(); lost=nl=0
        for o in d["list"]:
            n=o["net"]; loss=fr[n]-fin[n]; best=max(a[n] for a in allfr)-fin[n]
            k="LOST" if loss>5 else "NEVER"
            cnt[o["class"]+"/"+k]+=1
            if best>5 and loss<=5: cnt["lostvsAnyFR"]+=1
        g=lambda k:(j.get(k) or {}).get("deleted")
        fbn=sum(b_.get("accepted",0) for b_ in (j.get("fallback") or {}).get("batches",[])) if j.get("fallback") else None
        rows.append((b[8:34],sd.name,len(d["list"]),dict(d["classes"]) if isinstance(d["classes"],dict) else d["classes"],cnt,last.name,len(cands),g("legalize"),g("dangling"),g("starved"),fbn))
for r in rows: print(r)
json.dump([list(map(str,r)) for r in rows],open("runs/builder/e522/rows.json","w"))
