import sys, math, re
sys.path.insert(0, ".")
import router.fr_keepout.snap_ends as se
t = open("runs/builder/e392/karabas-with.dsn").read()
pads, vias = se._pads(t)
# bad ends: B.Cu wire ends on pads lacking B.Cu
n = 0
for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ("[^"]+"|[^\s()]+)', t):
    v = [float(a) for a in m.group(3).split()]
    nn = m.group(4).strip('"')
    for i in (0, len(v) - 2):
        for p in pads.get(nn, []):
            if math.hypot(p[0] - v[i], p[1] - v[i + 1]) <= 10 and p[2] and m.group(1) not in p[2]:
                n += 1
                if n <= 6:
                    near = sorted(math.hypot(q[0] - p[0], q[1] - p[1]) for ps in pads.values() for q in ps)[1:4]
                    print(nn, m.group(1), "pad", [round(a, 1) for a in p[:2]], sorted(p[2]), p[3], p[4], "w", m.group(2), "nearest", [round(a) for a in near])
print(n)
p = pads["/A3"][0] if False else [q for q in pads["/A3"] if abs(q[0]-153655) < 5][0]
print("near objects of /A3 pad")
for n2, ps in pads.items():
    for q in ps:
        if n2 != "/A3" and math.hypot(q[0]-p[0], q[1]-p[1]) < 3500: print(" pad", n2, [round(a) for a in q[:2]], q[3], q[4], sorted(q[2]))
for n2, vs in vias.items():
    for q in vs:
        if n2 != "/A3" and math.hypot(q[0]-p[0], q[1]-p[1]) < 3500: print(" via", n2, [round(a) for a in q[:2]])
for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ("[^"]+"|[^\s()]+)', t):
    v = [float(a) for a in m.group(3).split()]
    pts = list(zip(v[0::2], v[1::2]))
    if m.group(4).strip('"') != "/A3" and any(se._seg_d(p[0], p[1], pts[i], pts[i+1]) < 3000 for i in range(len(pts)-1)): print(" wire", m.group(4), m.group(1), m.group(2), [round(a) for a in v[:4]])
near = [q for ps in pads.values() for q in ps if math.hypot(q[0]-p[0], q[1]-p[1]) <= 6000.0]
print(len(near), sum(q[0] for q in near)/len(near), sum(q[1] for q in near)/len(near))
