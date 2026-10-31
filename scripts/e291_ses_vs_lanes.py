"""E291 part 3a: in Freerouting's raw .ses, other-net wires/vias crossing or within clearance of fixed lane wires of its .dsn.
usage: e291_ses_vs_lanes.py <fr-work dir> <stem>   (dsn units = ses units / 10; both 'um' with resolution 10)"""
import json, math, re, sys
from pathlib import Path

d = Path(sys.argv[1]); stem = sys.argv[2]
dsn = (d / (stem + ".dsn")).read_text()
ses = (d / (stem + ".ses")).read_text()
num = r"-?[\d.]+"
lanes = []
for m in re.finditer(r"\(wire \(path (\S+) (\d+)\s+([^)]*)\)\s*\(net ([^)]*)\)\s*\(type (\w+)\)", dsn):
    v = [float(x) for x in m.group(3).split()]
    lanes.append((m.group(1), float(m.group(2)), list(zip(v[0::2], v[1::2])), m.group(4), m.group(5)))
types = {}
for l in lanes:
    types[l[4]] = types.get(l[4], 0) + 1
allw = set()
for m in re.finditer(r"\(wire \(path (\S+) (\d+)\s+([^)]*)\)", dsn):
    v = [round(float(x)) for x in m.group(3).split()]
    t = tuple(zip(v[0::2], v[1::2]))
    allw.add((m.group(1), t)); allw.add((m.group(1), t[::-1]))
other = []
skipped = 0
via_other = []
for m in re.finditer(r"\(net ([^\s()]+)\s(.*?)\n      \)", ses, re.S):
    net, body = m.group(1), m.group(2)
    for w in re.finditer(r"\(path (\S+) (\d+)\s+([^)]*)\)", body):
        v = [float(x) / 10 for x in w.group(3).split()]
        pts = list(zip(v[0::2], v[1::2]))
        if (w.group(1), tuple((round(a), round(b)) for a, b in pts)) in allw:
            skipped += 1  # an input wire echoed back by Freerouting
            continue
        other.append((w.group(1), float(w.group(2)) / 10, pts, net))
    for vv in re.finditer(r"\(via (\S+) ([-\d.]+) ([-\d.]+)", body):
        via_other.append((vv.group(1), float(vv.group(2)) / 10, float(vv.group(3)) / 10, net))


def sd(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def cr(a, b, c, e):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, e) < 0 and o(c, e, a) * o(c, e, b) < 0


def segd(a, b, c, e):
    if cr(a, b, c, e):
        return 0.0
    return min(sd(a, c, e), sd(b, c, e), sd(c, a, b), sd(e, a, b))


CLR = 210.0
cross = near = 0
nets = set()
for (ly, w, pts, net) in other:
    for (ly2, w2, pts2, net2, t2) in lanes:
        if ly != ly2 or net == net2:
            continue
        hit = None
        for i in range(len(pts) - 1):
            for j in range(len(pts2) - 1):
                dd = segd(pts[i], pts[i + 1], pts2[j], pts2[j + 1])
                gap = dd - w / 2 - w2 / 2
                if hit is None or gap < hit:
                    hit = gap
        if hit is not None and hit < CLR:
            if hit <= -(w / 2 + w2 / 2) + 1e-6 or hit < 0:
                cross += 1
            else:
                near += 1
            nets.add(net)
vcl = 0
for (ly, x, y, net) in via_other:
    for (ly2, w2, pts2, net2, t2) in lanes:
        if net == net2:
            continue
        for j in range(len(pts2) - 1):
            if sd((x, y), pts2[j], pts2[j + 1]) - w2 / 2 - 300 < CLR:
                vcl += 1
                break
r = {"stem": stem, "lane_wires_in_dsn": len(lanes), "types": types, "layers": sorted(set(l[0] for l in lanes)),
     "lane_nets": len(set(l[3] for l in lanes)), "ses_other_paths_new": len(other), "echoed_input_paths": skipped, "ses_vias": len(via_other),
     "overlap_or_cross": cross, "within_clearance": near, "ses_nets_touching_lanes": len(nets), "vias_near_lanes": vcl,
     "lane_nets_in_ses": sum(1 for l in set(l[3] for l in lanes) if any(o[3] == l for o in other))}
print(json.dumps(r))
