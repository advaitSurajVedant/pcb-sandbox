"""run with /usr/bin/python3: dump pad centres for the near/far pads of every lane -> runs/builder/e295/pads.json"""
import json
import pcbnew
R = "runs/builder/e291/full/srambo/all"
b = pcbnew.LoadBoard(R + "/input.kicad_pcb")
lanes = json.load(open(R + "/fr-work/lanes.json"))
pads = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        c = p.GetPosition()
        pads[fp.GetReference() + "-" + p.GetNumber()] = (c.x / 1e6, c.y / 1e6, p.GetNetname())
out = {}
for k, ln in enumerate(lanes):
    out[k] = {"near": pads.get(ln["near"]), "far": pads.get(ln["far"])}
json.dump(out, open("runs/builder/e295/pads.json", "w"))
print(len(out), out[0])
