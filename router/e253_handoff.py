"""E253 step 1 (default-off test tool): graft P8000's legally laid bus-region wires (E250 litseq_fixed minus its plan
input's own copper) into P8000's real start board, locked (arm H) or ordinary (arm S).
usage: /usr/bin/python3 router/e253_handoff.py <start.kicad_pcb> <lay.kicad_pcb> <lay_input.kicad_pcb> <out.kicad_pcb> <fix|free>
Prints one JSON line. Nothing in shared code changes."""
import json
import shutil
import sys
from pathlib import Path

import pcbnew


def key(t):
    s, e = t.GetStart(), t.GetEnd()
    if t.GetClass() == "PCB_VIA":
        return ("v", s.x, s.y, t.GetNetname())
    a, b = sorted([(s.x, s.y), (e.x, e.y)])
    return ("t", t.GetLayer(), a, b, t.GetNetname(), t.GetWidth())


def main(start, lay, lay_in, out, mode):
    bs, bl, bi = (pcbnew.LoadBoard(p) for p in (start, lay, lay_in))
    old = {key(t) for t in bi.GetTracks()}
    nt = nv = 0
    nets = set()
    for t in bl.GetTracks():
        if key(t) in old:
            continue
        ni = bs.FindNet(t.GetNetname())
        if ni is None:
            continue
        if t.GetClass() == "PCB_VIA":
            c = pcbnew.PCB_VIA(bs)
            c.SetViaType(t.GetViaType())
            c.SetPosition(t.GetPosition())
            c.SetWidth(t.GetWidth())
            c.SetDrill(t.GetDrill())
            c.SetLayerPair(t.TopLayer(), t.BottomLayer())
            nv += 1
        else:
            c = pcbnew.PCB_TRACK(bs)
            c.SetStart(t.GetStart())
            c.SetEnd(t.GetEnd())
            c.SetWidth(t.GetWidth())
            c.SetLayer(t.GetLayer())
            nt += 1
        c.SetNet(ni)
        c.SetLocked(mode == "fix")
        bs.Add(c)
        nets.add(t.GetNetname())
    pcbnew.SaveBoard(out, bs)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = Path(start).with_suffix(ext)
        if s.exists():
            shutil.copyfile(s, Path(out).with_suffix(ext))
    print(json.dumps(dict(tracks=nt, vias=nv, nets=len(nets), mode=mode)))


if __name__ == "__main__":
    main(*sys.argv[1:6])
