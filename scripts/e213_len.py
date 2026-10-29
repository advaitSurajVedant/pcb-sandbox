"""E213: track length (mm) and vias of the nets of a plan's wires in each board. usage: e213_len.py plan.json board [board2 ...]"""
import json
import sys

import pcbnew

plan = json.load(open(sys.argv[1]))
nets = {n for b in plan["bundles"] for n in b["nets"]}
for f in sys.argv[2:]:
    b = pcbnew.LoadBoard(f)
    length, vias = 0.0, 0
    for t in b.GetTracks():
        if t.GetNetname() in nets:
            if t.GetClass() == "PCB_VIA":
                vias += 1
            else:
                length += t.GetLength() / 1e6
    print(f.split("/")[-1], "nets", len(nets), "len_mm", round(length, 1), "vias", vias)
