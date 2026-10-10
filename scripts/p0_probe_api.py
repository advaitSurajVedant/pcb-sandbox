import os
os.sched_setaffinity(0, set(range(8,16))|set(range(24,32)))
import sys
import pcbnew as P
print(P.Version())
b = P.LoadBoard(sys.argv[1])
f = [x for x in b.GetFootprints() if x.GetReference() == "ENC1"][0]
p = f.Pads()[0]
print([l for l in p.GetLayerSet().Seq()], repr(p.GetNetname()), p.GetAttribute())
print([m for m in dir(p) if "Poly" in m or "Shape" in m or "Hole" in m][:30])
s = p.GetEffectivePolygon(P.F_Cu)
print(type(s), [m for m in dir(s) if "ist" in m or "Area" in m or "Boolean" in m or "ollide" in m])
