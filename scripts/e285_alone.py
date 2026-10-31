"""usage: /usr/bin/python3 e285_alone.py <in.kicad_pcb> <out.kicad_pcb> <nets.json>: pads of nets not in the list made netless."""
import json, sys
import pcbnew
board = pcbnew.LoadBoard(sys.argv[1])
keep = set(json.load(open(sys.argv[3])))
for p in board.GetPads():
    if p.GetNetname() not in keep and p.GetNetCode() != 0:
        p.SetNetCode(0)
board.Save(sys.argv[2])
