"""E276: how many ribbon segments survive in each stage snapshot and the final board. usage: /usr/bin/python3 scripts/e276_survive.py"""
import json
from pathlib import Path
import pcbnew
R = Path(__file__).resolve().parents[1] / "runs/builder/e276"
for bd in sorted(R.glob("pcbench*")):
    d = bd / "forced"
    rb = pcbnew.LoadBoard(str(d / "fr-work/ribbon.kicad_pcb"))
    orig = pcbnew.LoadBoard(str(d / "alone_in.kicad_pcb"))
    old = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer()) for t in orig.GetTracks() if t.Type() != pcbnew.PCB_VIA_T}
    rib = [t for t in rb.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer()) not in old]
    out = {"ribbon_segs": len(rib)}
    files = sorted((d / "stages").glob("*.kicad_pcb")) + [d / "routed.kicad_pcb"]
    for f in files:
        b = pcbnew.LoadBoard(str(f))
        have = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer()) for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T}
        have |= {(k[2], k[3], k[0], k[1], k[4]) for k in have}
        out[f.name[:24]] = sum(1 for t in rib if (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer()) in have)
    print(bd.name[9:25], json.dumps(out))
