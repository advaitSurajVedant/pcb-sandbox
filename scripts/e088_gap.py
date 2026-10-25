"""E088 debug: edge gap between the DRC-reported track and pad (kitspace core copper)."""
import json
import sys

import pcbnew

b = "kitspace_120-channel-test-board"
brd = pcbnew.LoadBoard(f"runs/builder/e088/{b}/arm3/input.kicad_pcb")
d = json.load(open(f"runs/builder/e088/{b}.drc.json"))
for v in d["violations"][:4]:
    p = v["items"][0]["pos"]
    print(v["items"][0]["description"][:60], "|", v["items"][1]["description"][:50], p)
    tr = [t for t in brd.GetTracks() if t.GetClass() == "PCB_TRACK" and abs(t.GetStart().x / 1e6 - p["x"]) < 6 and abs(t.GetStart().y / 1e6 - p["y"]) < 6]
    ref = v["items"][1]["description"].split(" of ")[1].split(" ")[0]
    fp = brd.FindFootprintByReference(ref)
    for pd in fp.Pads():
        if pd.GetNumber() == "1":
            bb = pd.GetBoundingBox()
            print(" pad", ref, round(bb.GetLeft() / 1e6, 3), round(bb.GetTop() / 1e6, 3), round(bb.GetRight() / 1e6, 3), round(bb.GetBottom() / 1e6, 3),
                  "clr", pd.GetLocalClearance(None))
    for t in tr[:3]:
        print(" trk", t.GetNetname(), t.GetStart().x / 1e6, t.GetStart().y / 1e6, t.GetEnd().x / 1e6, t.GetEnd().y / 1e6, t.GetWidth() / 1e6)
