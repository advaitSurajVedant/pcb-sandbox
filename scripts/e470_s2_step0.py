"""E470 s2 step 0: per bundle end, designer's exit direction (first segment out of each pin) and pin-row geometry."""
import sys, math, json
sys.path.insert(0, ".")
import numpy as np, pcbnew
from router.fr_keepout import lane_ribbon_lay as L
ap = L.ap; mm = pcbnew.ToMM
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
INP = R + "input.kicad_pcb"; DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
bi = pcbnew.LoadBoard(INP); bd = pcbnew.LoadBoard(DES)
rb = ap.bundles_only(INP)
out = []
for b in rb["list"]:
    if (b["a"], b["b"]) not in [("RN5","U6"),("J5","U6"),("U1","U2")]: continue
    for end in ("ends_a","ends_b"):
        pts = b[end]; P = np.array(pts)
        row_ax = 0 if np.ptp(P[:,0]) > np.ptp(P[:,1]) else 1   # axis along the row
        perp = 1-row_ax
        sides = []
        for (x,y) in pts:
            best=None
            for p in bd.GetPads():
                q=p.GetPosition()
                d=math.hypot(mm(q.x)-x,mm(q.y)-y)
                if d<0.3 and p.GetNetCode()!=0 and (best is None or d<best[0]): best=(d,p)
            if not best: sides.append("nopad"); continue
            p=best[1]; net=p.GetNetCode(); c=(mm(p.GetPosition().x),mm(p.GetPosition().y))
            dirs=[]
            for t in bd.GetTracks():
                if t.GetNetCode()!=net or t.GetClass()!="PCB_TRACK": continue
                a=(mm(t.GetStart().x),mm(t.GetStart().y)); e=(mm(t.GetEnd().x),mm(t.GetEnd().y))
                for s,o in ((a,e),(e,a)):
                    if math.dist(s,c)<0.4 and math.dist(o,c)>0.3: dirs.append((o[0]-c[0],o[1]-c[1]))
            if not dirs: sides.append("none"); continue
            d=dirs[0]
            sides.append(("+" if d[perp]>0 else "-")+"xy"[perp])
        out.append(dict(bundle=b["a"]+"-"+b["b"],n=len(pts),end=end,row="xy"[row_ax],pins=[p[:] for p in pts][:1],sides=sides))
for o in out: print(o["bundle"],o["end"],o["n"],"row along",o["row"],o["sides"], o["pins"])
json.dump(out,open("runs/builder/e470/s2_step0.json","w"),indent=1)
