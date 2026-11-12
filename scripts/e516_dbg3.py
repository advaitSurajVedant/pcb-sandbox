import sys
sys.path.insert(0, "scripts")
import e516_check as C
import e516_lay as L

for p in L.B["pads"]:
    if abs(p[0] - 97.79) < .1 and 48 < p[1] < 53:
        print(p, L.B["nets"][p[7]])
segs, v = C.designer_copper()
for s in segs:
    if s["net"] == "/PA0" and (abs(s["x1"] - 97.79) < .3 or abs(s["x2"] - 97.79) < .3):
        print(s)
