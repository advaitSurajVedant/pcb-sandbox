"""E497 s1: per-open-net free layer on v65 routed board (informational). Usage: e497_layers.py > table"""
import json, math, pcbnew
base = 'runs/autopsy/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board.json'
d = json.load(open(base))
b = pcbnew.LoadBoard(d['routed'])
mm = pcbnew.ToMM
clr = d['rules']['clearance']
LAY = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu}


def segdist(p, a, c):
    ax, ay = a; cx, cy = c; px, py = p
    dx, dy = cx - ax, cy - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def pt(v): return (mm(v.x), mm(v.y))


def segseg(a, c, p, q):
    # min distance between segments (sampling-free: endpoints + crossing check)
    def ccw(A, B, C): return (C[1]-A[1])*(B[0]-A[0]) - (B[1]-A[1])*(C[0]-A[0])
    if ccw(a, c, p)*ccw(a, c, q) < 0 and ccw(p, q, a)*ccw(p, q, c) < 0:
        return 0.0
    return min(segdist(p, a, c), segdist(q, a, c), segdist(a, p, q), segdist(c, p, q))


res = []
for o in d['list']:
    net = o['net']; A = tuple(o['a']); B = tuple(o['b']); w = o['width']
    # pad kinds at ends
    ends = []
    for P in (A, B):
        best = None
        for pad in b.GetPads():
            if pad.GetNetname() != net: continue
            dd = math.hypot(mm(pad.GetPosition().x) - P[0], mm(pad.GetPosition().y) - P[1])
            if best is None or dd < best[0]: best = (dd, pad)
        pad = best[1] if best else None
        if pad is None: ends.append('?'); continue
        th = pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
        sides = [n for n, l in LAY.items() if pad.IsOnLayer(l)]
        ends.append('TH' if th else 'SMD:' + '+'.join(s[0] for s in sides))
    per = {}
    for ln, L in LAY.items():
        blk = {}
        for t in b.GetTracks():
            if t.GetNetname() == net: continue
            if t.Type() == pcbnew.PCB_VIA_T:
                if not t.IsOnLayer(L): continue
                dist = segdist(pt(t.GetPosition()), A, B) - mm(t.GetWidth(L)) / 2
            else:
                if t.GetLayer() != L: continue
                dist = segseg(A, B, pt(t.GetStart()), pt(t.GetEnd())) - mm(t.GetWidth()) / 2
            if dist < w / 2 + clr:
                blk[t.GetNetname()] = blk.get(t.GetNetname(), 0) + 1
        for pad in b.GetPads():
            if pad.GetNetname() == net or not pad.IsOnLayer(L): continue
            bb = pad.GetBoundingBox()
            c = pt(pad.GetPosition()); r = max(mm(bb.GetWidth()), mm(bb.GetHeight())) / 2
            if segdist(c, A, B) - r < w / 2 + clr:
                blk[pad.GetNetname()] = blk.get(pad.GetNetname(), 0) + 1
        per[ln] = blk
    res.append(dict(net=net, cls=o['class'], len=o['length'], ends=ends, F=per['F.Cu'], B=per['B.Cu']))
json.dump(res, open('runs/builder/e497/s1_layers.json', 'w'), indent=1)
for r in res:
    print(r['net'], r['cls'], r['len'], r['ends'], 'F:', len(r['F']), 'B:', len(r['B']))
