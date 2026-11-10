"""E488 s1: designer whole-net copper of karabas bus nets -> data/trunks-e488/c82febb9497cd46e.json (base plan minus those nets, plus designer copper type fix).
usage (system python, pcbnew): /usr/bin/python3 scripts/e488_kb_extract.py"""
import json, pcbnew
R = "/home/advait/pcb-sandbox/"
NETS = ["/KB4", "/KB5", "/KB6", "/KB7", "/D3", "/D4", "/D5", "/D6", "/SPECIAL", "/MAGIC", "/TURBO"]
KEY = "c82febb9497cd46e"
b = pcbnew.LoadBoard(R + "runs/builder/e381/karabas/designer_converted.kicad_pcb")
mm = pcbnew.ToMM
segs, vias = [], []
for t in b.GetTracks():
    n = t.GetNetname()
    if n not in NETS:
        continue
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        vias.append(dict(net=n, x=round(mm(p.x), 4), y=round(mm(p.y), 4), dia=mm(t.GetWidth()), drill=mm(t.GetDrill()), type="fix", hop=None))
    else:
        a, e = t.GetStart(), t.GetEnd()
        segs.append(dict(net=n, layer=b.GetLayerName(t.GetLayer()), w=mm(t.GetWidth()), a=[round(mm(a.x), 4), round(mm(a.y), 4)], b=[round(mm(e.x), 4), round(mm(e.y), 4)], type="fix"))
base = json.load(open(R + "data/trunks/" + KEY + ".json"))
bs0, bv0 = len(base["segments"]), len(base.get("vias", []))
base["segments"] = [s for s in base["segments"] if s["net"] not in NETS] + segs
base["vias"] = [v for v in base.get("vias", []) if v["net"] not in NETS] + vias
import os
os.makedirs(R + "data/trunks-e488", exist_ok=True)
json.dump(base, open(R + "data/trunks-e488/" + KEY + ".json", "w"))
per = {n: (sum(1 for s in segs if s["net"] == n), sum(1 for v in vias if v["net"] == n)) for n in NETS}
print(json.dumps(dict(base_segs=bs0, base_vias=bv0, new_segs=len(base["segments"]), new_vias=len(base["vias"]), designer_segs=len(segs), designer_vias=len(vias), per_net=per)))
