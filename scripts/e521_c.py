import json, collections
import pcbnew
b = "pcbench__Aleste-520EX_aleste"
d = json.load(open("runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2/%s.json" % b))
nets = set(o["net"] for o in d["list"] if o["class"] == "wires")
W = "runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2/%s/s0/" % b


def L(p):
    c = collections.Counter()
    for t in pcbnew.LoadBoard(p).GetTracks():
        if t.GetClass() == "PCB_TRACK":
            c[t.GetNetname()] += t.GetLength() / 1e6
    return c


fr = L(W + "fr-work/p2-out-2.kicad_pcb")
fin = L(W + "routed.kicad_pcb")
print(len(nets), "wire-blocked nets")
for n in sorted(nets):
    print(n[:28], round(fr[n], 1), round(fin[n], 1))
print("nets losing >5mm:", sum(1 for n in nets if fr[n] - fin[n] > 5))
