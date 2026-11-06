"""E394 step 3: own clearance check on the handed DSN (k1.dsn): every via and every F/B wire of the added stubs vs all
other-net pads (rect), wires (same layer) and vias in the final text. usage: e394_fan_check.py in_with.dsn out.dsn"""
import sys, os, re, math
sys.path.insert(0, ".")
os.environ["PCB_E394_FANOUT"] = "1"
import router.fr_keepout.snap_ends as se
from router.fr_keepout.snap_ends import snap_dsn

src, out = sys.argv[1], sys.argv[2]
o, st = snap_dsn(open(src).read())
open(out, "w").write(o)
pads, _ = se._pads(o)
NET = se._NET
wires = []
for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ' + NET, o):
    v = [float(a) for a in m.group(3).split()]
    wires.append((m.group(4).strip('"'), m.group(1), float(m.group(2)) / 2, list(zip(v[0::2], v[1::2]))))
vias = [(m.group(4).strip('"'), float(m.group(2)), float(m.group(3))) for m in
        re.finditer(r'\(via ("[^"]+"|\S+)\s+([-\d.]+) ([-\d.]+) \(net ' + NET + r'\)', o)]
clr, vr = 200.0, 400.0
viol = []
for nn, lay, x0, y0, vx, vy, w in st.get("stubs", []):
    hw = w / 2
    pts = [(x0 + (vx - x0) * i / 40, y0 + (vy - y0) * i / 40) for i in range(41)]
    for px, py in pts:
        for n2, ps in pads.items():
            if n2 != nn:
                for q in ps:
                    d = math.hypot(max(abs(px - q[0]) - q[3], 0), max(abs(py - q[1]) - q[4], 0))
                    if d < hw + clr - 1 and (not q[2] or lay in q[2]):
                        viol.append(("stub-pad", nn, n2))
        for n2, ly2, hw2, wp in wires:
            if n2 != nn and ly2 == lay and any(se._seg_d(px, py, wp[i], wp[i + 1]) < hw + hw2 + clr - 1 for i in range(len(wp) - 1)):
                viol.append(("stub-wire", nn, n2))
        for n2, a, b in vias:
            if n2 != nn and math.hypot(px - a, py - b) < hw + vr + clr - 1:
                viol.append(("stub-via", nn, n2))
    for n2, ps in pads.items():  # the via itself vs pads and wires on both layers
        if n2 != nn and any(math.hypot(max(abs(vx - q[0]) - q[3], 0), max(abs(vy - q[1]) - q[4], 0)) < vr + clr - 1 for q in ps):
            viol.append(("via-pad", nn, n2))
    for n2, ly2, hw2, wp in wires:
        if n2 != nn and any(se._seg_d(vx, vy, wp[i], wp[i + 1]) < vr + hw2 + clr - 1 for i in range(len(wp) - 1)):
            viol.append(("via-wire", nn, n2))
    for n2, a, b in vias:
        if n2 != nn and math.hypot(vx - a, vy - b) < 2 * vr + clr - 1:
            viol.append(("via-via", nn, n2))
print("stubs", len(st.get("stubs", [])), "violations", len(set(viol)), sorted(set(viol))[:6])
