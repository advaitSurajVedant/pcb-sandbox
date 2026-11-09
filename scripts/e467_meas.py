"""E467 s2 part A (/usr/bin/python3): designer's via pattern for nets of the 38 loose ends. Writes runs/builder/e467/s2_meas.json"""
import json, math, collections, pcbnew
mm = pcbnew.ToMM
D = pcbnew.LoadBoard("runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
ends = json.load(open("runs/builder/e465/s9_ends.json"))
nets = sorted(set(e["net"] for e in ends))
pads = [p for p in D.GetPads()]
vias = [t for t in D.GetTracks() if t.GetClass() == "PCB_VIA"]
trk = [t for t in D.GetTracks() if t.GetClass() != "PCB_VIA"]
out = {}
for n in nets:
    ps = [p for p in pads if p.GetNetname() == n and p.GetParentFootprint().GetReference() in ("U2","U1","U6","RN5","J5","J6")]
    vs = [v for v in vias if v.GetNetname() == n]
    for p in ps:
        pc = (mm(p.GetPosition().x), mm(p.GetPosition().y))
        ref = p.GetParentFootprint().GetReference()
        layers = [D.GetLayerName(l) for l in p.GetLayerSet().Seq()][:2]
        # first via by walking: nearest via
        best = None
        for v in vs:
            vp = (mm(v.GetPosition().x), mm(v.GetPosition().y)); d = math.dist(pc, vp)
            if best is None or d < best[0]: best = (d, vp, mm(v.GetWidth()))
        out.setdefault(ref, []).append(dict(net=n, pad=p.GetNumber(), pc=pc, th=p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH,
            size=(round(mm(p.GetSizeX()),2), round(mm(p.GetSizeY()),2)), via=best and (round(best[0],2), best[1], best[2])))
json.dump(out, open("runs/builder/e467/s2_meas.json","w"))
for ref, L in out.items():
    ds = sorted(x["via"][0] for x in L if x["via"])
    print(ref, len(L), "hop mm", ds)
