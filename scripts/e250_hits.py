"""E250 Part A: name the nets hit by each DIRECTFAIL and whether the input board has copper of that net there"""
import json
import pcbnew

D = "runs/builder/e250/DE/"
b = pcbnew.LoadBoard(D + "plain_input.kicad_pcb")
names = {}
for nm, ni in b.GetNetInfo().NetsByName().items():
    names[ni.GetNetCode()] = str(nm)
rows = json.load(open("runs/builder/e250/tableA.json"))
rep = json.load(open(D + "literal_report.json"))["bundles"]
M = 1e6
for r, x in zip(rep, rows):
    if r["laid"] or not r["fails"] or len(r["fails"][0]) < 3 or not r["fails"][0][2].startswith("wire"):
        continue
    k, net, lay, xy, dims = r["fails"][0][2].split("|")
    cx, cy = [float(t) for t in xy.split(",")]
    inp = 0
    for t in b.GetTracks():
        if t.GetNetCode() == int(net) and t.GetBoundingBox().Contains(pcbnew.VECTOR2I(int(cx * M), int(cy * M))):
            inp += 1
    print(x["i"], x["net"], "hits", names.get(int(net), net), "@", xy, dims, "INPUT copper" if inp else "planned/laid copper")
