import sys
sys.path.insert(0, ".")
import pcbnew
from router.fr_keepout.lane_room import _sd
rb = pcbnew.LoadBoard("runs/builder/e299b/srambo/stages/01-ribbons.kicad_pcb")
b = pcbnew.LoadBoard("runs/builder/e299b/srambo/input.kicad_pcb")
for ref, n in (("P11", "3"), ("U1", "49")):
    c = b.FindFootprintByReference(ref).FindPadByNumber(n).GetPosition(); pc = (c.x / 1e6, c.y / 1e6)
    d = sorted((round(_sd(pc, (t.GetStart().x / 1e6, t.GetStart().y / 1e6), (t.GetEnd().x / 1e6, t.GetEnd().y / 1e6)) - t.GetWidth() / 2e6, 2), t.GetNetname(), t.GetLayerName()) for t in rb.GetTracks() if t.GetClass() != "PCB_VIA")[:4]
    print(ref, n, d)
print(len(list(rb.GetTracks())))
