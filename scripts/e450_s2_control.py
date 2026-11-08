"""E450 s2 control: same count as e450_s1 at the vias block-first DID place for crossing (non-intra) nets on karabas bf board."""
import re, sys, math, json
sys.path.insert(0, "/home/advait/pcb-sandbox")
from router.fr_keepout import blockfirst
B = "karabas-nano_karabas-nano-revB"
W = "/home/advait/pcb-sandbox/runs/builder/e439/c1/work/bf-" + B + "/"
intra = set(blockfirst.load(W + "input.kicad_pcb")["intra"])
txt = open(W + "routed.kicad_pcb").read()
names = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
segs = [(float(a), float(b), float(c), float(d), float(w), l, names[int(n)]) for a, b, c, d, w, l, n in re.findall(
    r'\(segment\s*\(start ([\d.-]+) ([\d.-]+)\)\s*\(end ([\d.-]+) ([\d.-]+)\)\s*\(width ([\d.]+)\)\s*\(layer "(\w\.Cu)"\)\s*\(net (\d+)\)', txt)]
vias = [(float(m.group(1)), float(m.group(2)), names[int(m.group(3))]) for m in re.finditer(r'\(via\s*\(at ([\d.-]+) ([\d.-]+)\)[\s\S]{0,200}?\(net (\d+)\)', txt)]


def pd(px, py, s):
    x1, y1, x2, y2 = s[:4]
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


res = {}
for label, sel in (("crossing-net vias", lambda n: n not in intra), ("all vias", lambda n: True)):
    n = anyc = both = 0
    for vx, vy, vn in vias:
        if not sel(vn):
            continue
        near = {"F.Cu": set(), "B.Cu": set()}
        for s in segs:
            if s[6] != vn and pd(vx, vy, s) - s[4] / 2 < 0.9:
                near[s[5]].add(s[6])
        st = {l: {x for x in near[l] if x in intra} for l in near}
        n += 1
        anyc += bool(st["F.Cu"] or st["B.Cu"])
        both += bool(st["F.Cu"] and st["B.Cu"])
    res[label] = dict(n=n, any_s1=anyc, s1_both_layers=both)
print(json.dumps(res))
open("/home/advait/pcb-sandbox/runs/builder/e450/s2_control.json", "w").write(json.dumps(res))
