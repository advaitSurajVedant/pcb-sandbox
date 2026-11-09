"""E466 s1 dry fit: for each of the 26 SMD loose ends (pad on F.Cu, ribbon on B.Cu) put a 0.4/0.8 via at the ribbon end and a
straight F.Cu stub via->same-net pad; count hits against foreign copper on the locked board. /usr/bin/python3"""
import json, math, collections, pcbnew
mm = pcbnew.ToMM
b = pcbnew.LoadBoard("runs/builder/e465/s8/locked.kicad_pcb")
ns = b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
w = mm(ns.GetTrackWidth()); clr = mm(ns.GetClearance())
VR = 0.4
A = [a for a in json.load(open("runs/builder/e466/s1.json"))["A"] if a["padtype"] == "smd" and a["padlayer"] != a["layer"]]
pads = list(b.GetPads())
trk = list(b.GetTracks())
segs = [t for t in trk if t.GetClass() == "PCB_TRACK"]
vias = [t for t in trk if t.GetClass() == "PCB_VIA"]
P = lambda x, y: pcbnew.VECTOR2I(int(x * 1e6), int(y * 1e6))


def dseg(p, a, c):
    ax, ay = a; cx, cy = c
    dx, dy = cx - ax, cy - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def hit(pt, rad, net, layers):
    """what foreign copper lies within rad of pt (copper edge to circle edge, clearance included in rad)"""
    out = []
    for p in pads:
        if p.GetNetname() == net or not any(p.IsOnLayer(l) for l in layers):
            continue
        if p.HitTest(P(*pt), int(rad * 1e6)):
            out.append("pad " + p.GetParentFootprint().GetReference() + "." + p.GetNumber())
    for s in segs:
        if s.GetNetname() == net or s.GetLayer() not in layers:
            continue
        a = (mm(s.GetStart().x), mm(s.GetStart().y)); c = (mm(s.GetEnd().x), mm(s.GetEnd().y))
        if dseg(pt, a, c) < rad + mm(s.GetWidth()) / 2:
            out.append("trk " + s.GetNetname())
    for v in vias:
        if v.GetNetname() != net and math.dist(pt, (mm(v.GetPosition().x), mm(v.GetPosition().y))) < rad + 0.4:
            out.append("via " + v.GetNetname())
    return out


res = []
for a in A:
    net = a["net"]; e = a["end"]
    pad = [p for p in pads if p.GetNetname() == net and p.GetParentFootprint().GetReference() + "." + p.GetNumber() == a["pad"]][0]
    pc = (mm(pad.GetPosition().x), mm(pad.GetPosition().y))
    vh = hit(e, VR + clr, net, [pcbnew.F_Cu, pcbnew.B_Cu])
    n = max(1, int(math.dist(e, pc) / 0.05))
    sh = set()
    for i in range(n + 1):
        q = (e[0] + (pc[0] - e[0]) * i / n, e[1] + (pc[1] - e[1]) * i / n)
        sh.update(hit(q, w / 2 + clr, net, [pcbnew.F_Cu]))
    res.append(dict(net=net, pad=a["pad"], d=a["d"], via_hits=vh, stub_hits=sorted(sh), ok=not vh and not sh))
json.dump(res, open("runs/builder/e466/s1_fit.json", "w"), indent=0)
c = collections.Counter()
for r in res:
    c[(r["pad"].split(".")[0], r["ok"], "via" if r["via_hits"] else ("stub" if r["stub_hits"] else "-"))] += 1
print(len(res), sum(r["ok"] for r in res), "fit; w,clr", w, clr)
for k, v in sorted(c.items()):
    print(v, k)
