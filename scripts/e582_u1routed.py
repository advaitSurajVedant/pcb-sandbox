"""E582: U1 nets (the walled ends) that we did route, and their trace widths next to U1."""
import json, collections
import pcbnew
B = pcbnew.LoadBoard("runs/e580/out/r1/newer-motor-controllers_stm32f407riser/routed.kicad_pcb")
walled = {w["net"] for w in json.load(open("runs/e582/walls.json"))}
u1 = B.FindFootprintByReference("U1")
nets = {p.GetNetname() for p in u1.Pads() if p.GetNetname()}
tr = collections.defaultdict(list)
for t in B.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        tr[t.GetNetname()].append(round(t.GetWidth() / 1e6, 3))
rt = [n for n in nets if n not in walled and tr.get(n)]
print(json.dumps({"U1_nets": len(nets), "walled": len(nets & walled), "routed_with_copper": len(rt),
                  "widths_on_routed": dict(collections.Counter(w for n in rt for w in tr[n])),
                  "pad_gap_mm": sorted({round(min(abs(a.GetPosition().x - b.GetPosition().x) + abs(a.GetPosition().y - b.GetPosition().y) for b in u1.Pads() if b is not a) / 1e6, 2) for a in list(u1.Pads())[:5]})}))
