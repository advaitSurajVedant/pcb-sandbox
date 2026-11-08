"""E450 step 1: for each via-cause extra open of karabas bf, which nets sit near the layer-change spot per layer."""
import json, re, sys, math, collections
sys.path.insert(0, "/home/advait/pcb-sandbox")
from router.fr_keepout import blockfirst
R = "/home/advait/pcb-sandbox/runs/builder/e449/"
B = "karabas-nano_karabas-nano-revB"
W = "/home/advait/pcb-sandbox/runs/builder/e439/c1/work/"
bf = json.load(open(R + "bf-" + B + ".json"))
pl = json.load(open(R + "plain-" + B + ".json"))
intra = set(blockfirst.load(W + "bf-" + B + "/input.kicad_pcb")["intra"])
txt = open(W + "bf-" + B + "/routed.kicad_pcb").read()
names = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
segs = []
for m in re.finditer(r'\(segment\s*\(start ([\d.-]+) ([\d.-]+)\)\s*\(end ([\d.-]+) ([\d.-]+)\)\s*\(width ([\d.]+)\)\s*\(layer "(\w\.Cu)"\)\s*\(net (\d+)\)', txt):
    x1, y1, x2, y2, w, l, n = m.groups()
    segs.append((float(x1), float(y1), float(x2), float(y2), float(w), l, names[int(n)]))
vias = []
for m in re.finditer(r'\(via\s*\(at ([\d.-]+) ([\d.-]+)\)[\s\S]{0,200}?\(net (\d+)\)', txt):
    vias.append((float(m.group(1)), float(m.group(2)), names[int(m.group(3))]))


def key(o):
    p = sorted([tuple(o["a"]), tuple(o["b"])])
    return (o["net"], tuple(round(v, 1) for v in p[0]), tuple(round(v, 1) for v in p[1]))


pk = {key(o) for o in pl["list"]}
extra = [o for o in bf["list"] if key(o) not in pk and o["class"] == "via"]


def pd(px, py, s):
    x1, y1, x2, y2 = s[:4]
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


RAD = 0.9
rows = []
c = collections.Counter()
for o in extra:
    ax, ay = o["a"]
    bx, by = o["b"]
    pts = [(ax + (bx - ax) * i / 8, ay + (by - ay) * i / 8) for i in range(9)]
    near = {"F.Cu": set(), "B.Cu": set()}
    for s in segs:
        if s[6] == o["net"]:
            continue
        if min(pd(px, py, s) - s[4] / 2 for px, py in pts) < RAD:
            near[s[5]].add(s[6])
    nv = {v[2] for v in vias if v[2] != o["net"] and min(math.hypot(v[0] - px, v[1] - py) for px, py in pts) < RAD + 0.4}
    st = {l: sorted(n for n in near[l] if n in intra) for l in near}
    ot = {l: sorted(n for n in near[l] if n not in intra) for l in near}
    anyst = bool(st["F.Cu"] or st["B.Cu"] or any(n in intra for n in nv))
    both = bool(st["F.Cu"]) and bool(st["B.Cu"])
    only = anyst and not (ot["F.Cu"] or ot["B.Cu"] or any(n not in intra for n in nv))
    c["any_stage1"] += anyst
    c["both_layers_stage1"] += both
    c["only_stage1"] += only
    c["any_other"] += bool(ot["F.Cu"] or ot["B.Cu"])
    c["no_blocker_found"] += not (near["F.Cu"] or near["B.Cu"] or nv)
    c["power_open"] += bool(o.get("power"))
    rows.append((o["net"], o["a"], o["b"], o["length"], st, ot, sorted(nv), anyst, both, only))
n = len(extra)
md = ["# E450 step 1 (informational): who sits at the layer-change spot of block-first's %d extra via-cause opens, karabas-nano" % n,
      "Method: scripts/e450_s1.py. Routed bf board (E439), track-to-open-segment distance < %s mm (via 0.8 + gap + wire) per layer, nets other than the open's own. Stage-1 = blockfirst.load(...)['intra'] (%d nets), laid before stage 2 by construction. E439's stages/ hold stage-2 router stages only, no stage-1 snapshot, so 'laid before stage 2' = membership in intra." % (RAD, len(intra)),
      "| net | a | b | len | stage-1 F | stage-1 B | other F | other B | vias near | any s1 | s1 both layers | only s1 |", "|" + "---|" * 12]
for r in rows:
    net, a, b, L, st, ot, nv, an, bo, on = r

    def f(l):
        return ",".join(l[:5]) + ("+%d" % (len(l) - 5) if len(l) > 5 else "")
    md.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %d | %d | %d |" % (net, a, b, L, f(st["F.Cu"]), f(st["B.Cu"]), f(ot["F.Cu"]), f(ot["B.Cu"]), f(nv), an, bo, on))
md += ["", "## Totals (n=%d; power opens %d)" % (n, c["power_open"]),
       "- with a stage-1 net among the blockers: %d of %d" % (c["any_stage1"], n),
       "- stage-1 nets on both layers at the spot: %d of %d" % (c["both_layers_stage1"], n),
       "- only stage-1 nets (no other blocker): %d of %d" % (c["only_stage1"], n),
       "- some non-stage-1 blocker: %d; nothing found within radius: %d" % (c["any_other"], c["no_blocker_found"])]
verdict = "half or more -> spec of step 2" if c["any_stage1"] * 2 >= n else "under half -> stop E450"
md.append("- Rule: %s (%d/%d)" % (verdict, c["any_stage1"], n))
open("/home/advait/pcb-sandbox/runs/builder/e450/s1.md", "w").write("\n".join(md) + "\n")
print(dict(c), n, verdict, len(segs), len(vias))
