"""E299: copper within R mm of a point and of the pad-to-pad line of a net, final board; lane items marked.
usage: e299_a13.py <board> <net> <x> <y> [R]"""
import math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from eval import geom, sexpr
from router.fr_keepout.legalize import seg_key
b, net, x, y = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); R = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
d = ROOT / "runs/builder/e299" / b
def segs(p):
    t = sexpr.parse_file(p); nm = geom.netmap(t); o = []
    for c in t:
        h = sexpr.head(c)
        if h == "segment":
            w = sexpr.find(c, "width"); o.append((seg_key(c), geom.xy(c, "start"), geom.xy(c, "end"), float(w[1]), str(sexpr.find(c, "layer")[1]), geom.net_of(c, nm)))
        elif h == "via":
            q = geom.xy(c, "at"); o.append((("via",), q, q, 0.6, "*", geom.net_of(c, nm)))
    return t, o
def sd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]; n = dx * dx + dy * dy
    t = 0 if n == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
_, inp = segs(d / "input.kicad_pcb"); _, rib = segs(d / "stages/01-ribbons.kicad_pcb")
ik = {i[0] for i in inp}; lane = {i[0] for i in rib if i[0] not in ik}
t, fin = segs(d / (sys.argv[6] if len(sys.argv) > 6 else "routed.kicad_pcb"))
pads = []
for fp in sexpr.children(t, "footprint"):
    for pd in sexpr.children(fp, "pad"):
        pass
# pad positions of the net via geom
try:
    P = [p for p in geom.pads(t) if p.net == net]
except Exception as e:
    P = []; print("pads err", e)
pp = [(p.x, p.y) for p in P]
print("net pads:", [(getattr(p,"ref",""), getattr(p,"number",getattr(p,"name","")), round(p.x, 2), round(p.y, 2)) for p in P][:6])
def near(f):
    r = {}
    for s in fin:
        if s[5] == net: continue
        dd = f(s) - s[3] / 2
        if dd < R:
            r.setdefault((s[5], s[4], s[0] in lane), round(dd, 2))
            r[(s[5], s[4], s[0] in lane)] = min(r[(s[5], s[4], s[0] in lane)], round(dd, 2))
    return r
print("near via site:", sorted(near(lambda s: sd((x, y), s[1], s[2])).items(), key=lambda kv: kv[1])[:12])
if len(pp) >= 2:
    a, c = pp[0], pp[-1]
    r = near(lambda s: min(sd(s[1], a, c), sd(s[2], a, c), sd(a, s[1], s[2]), sd(c, s[1], s[2])))
    print("near pad line (net, layer, is_lane): gap", len(r), sorted(r.items(), key=lambda kv: kv[1])[:12])
print("dbg input segs", len(inp), "ribbon segs", len(rib), "lane", len(lane), "final", len(fin), "final in lane", sum(1 for s in fin if s[0] in lane))
