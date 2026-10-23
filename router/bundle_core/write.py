"""Write lanes as tracks into a copy of the board (needs pcbnew; system python3)."""
import pcbnew

NM = 1e6


def write_lanes(src, dst, lanes):
    b = pcbnew.LoadBoard(str(src))
    n = 0
    for ln in lanes:
        net = b.FindNet(ln["net"])
        if net is None:
            continue
        for a, c in zip(ln["poly"], ln["poly"][1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(int(round(a[0] * NM)), int(round(a[1] * NM))))
            t.SetEnd(pcbnew.VECTOR2I(int(round(c[0] * NM)), int(round(c[1] * NM))))
            t.SetWidth(int(round(ln["width"] * NM)))
            t.SetLayer(b.GetLayerID(ln["layer"]))
            t.SetNet(net)
            b.Add(t)
            n += 1
    b.Save(str(dst))
    return n
