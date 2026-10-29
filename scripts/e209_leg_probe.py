"""ASCII picture of the obstacle mask around a failing leg start (run with /usr/bin/python3)"""
import sys

sys.path.insert(0, "router/core")
sys.path.insert(0, "router/escape")
import numpy as np
import e197_stubs as S
import ribpath as RP
import ribleg as RL

MM = 1e6
c = S.Ctx("runs/builder/e209/rib/input.kicad_pcb")
f = RP.Field(c, MM)
print("clr", c.clr / MM, "edge", c.edge_clr / MM)
cx, cy = 153.67, 53.98
layer = "B.Cu"
w = 0.25
q = w / 2 + c.clr / MM
for (bx0, by0, bx1, by1, nm) in f.pads[layer]:
    if bx1 > cx - 4 and bx0 < cx + 4 and by1 > cy - 2 and by0 < cy + 6:
        print("pad", nm, round(bx0, 2), round(by0, 2), round(bx1, 2), round(by1, 2))
