"""E295 s3: offenders of legalize pass 1 on stage 02 (E291 srambo), for the lane nets: who names them, which partner."""
import json, re, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, ".")
from eval import drc, geom, metrics, sexpr
from router.fr_keepout import legalize as LG, lane_ribbon as LR

R = Path("runs/builder/e291/full/srambo/all")
W = Path("runs/builder/e295/why")
b02 = W / "02.kicad_pcb"
inp = R / "input.kicad_pcb"
LG.LOCKED = LR.locked_keys(R / "fr-work")
r = drc.run(b02, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
tree = sexpr.parse_file(b02)
base = {u for c in geom.copper(sexpr.parse_file(inp)) if (u := geom.uuid_of(c))}
routed = {u for c in geom.copper(tree) if (u := geom.uuid_of(c))} - base
names = dict(re.findall(r'\(net (\d+) "([^"]*)"\)', b02.read_text()))
netof, kind = {}, {}
for c in geom.copper(tree):
    n = sexpr.find(c, "net")
    u = geom.uuid_of(c)
    if n and u:
        netof[u] = names.get(str(n[1]), "?")
lock = LG.locked_uuids(tree)
lanes = json.load(open(R / "fr-work/lanes.json"))
lanenets = {l["net"] for l in lanes}
unc = set()
for it in json.load(open("runs/builder/e294/drc08.json"))["unconnected_items"]:
    for i in it["items"]:
        m = re.search(r"\[([^\]]+)\]", i["description"])
        if m:
            unc.add(m.group(1))
bad = LG.offenders(r["report"], routed, None, lock)
print("locked", len(lock), "offenders", len(bad))
cnt = Counter()
for v in r["report"].get("violations") or []:
    if v.get("type") not in LG.CONFLICT_TYPES:
        continue
    its = v.get("items") or []
    for i in its:
        u = i.get("uuid")
        if u in bad and netof.get(u) in lanenets and u not in lock:
            oth = [x for x in its if x.get("uuid") != u]
            if not oth:
                p = "-"
            else:
                o = netof.get(oth[0].get("uuid"), "input-pad")
                p = "lane-net" if o in lanenets else ("GND" if o == "GND" else ("locked-lane" if oth[0].get("uuid") in lock else "other"))
                if oth[0].get("uuid") in lock:
                    p = "locked-lane-copper"
            cnt[(netof[u] in unc, v["type"], p)] += 1
for k, n in sorted(cnt.items(), key=lambda x: -x[1])[:16]:
    print(k, n)

# gap test: is the clash inside some lane's [a,c] stretch (copper put back that Freerouting never saw)?
import math
STEP = LR.STEP
rank = {}
regs = []
for ln in lanes:
    g = ln.get("group")
    rank[g] = rank.get(g, 0) + 1
    a = rank[g] * STEP
    d0 = ln["w"] + ln["clr"] + LR.GAPX
    c = a + max(LR.CLR0, d0)
    pts = ln["pts"]
    Lt = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:]))
    for s0, s1 in ((a, c), (Lt - c, Lt - a)):
        regs.append((LR.__dict__["_cut"](LR.__dict__["_cut"](pts, s0)[::-1], Lt - s1)[::-1] if False else None, s0, s1, pts))
def at(pts, d):
    left = d
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L >= left:
            f = left / L if L else 0
            return (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)
        left -= L
    return tuple(pts[-1])
samples = []
for _, s0, s1, pts in regs:
    for i in range(6):
        samples.append(at(pts, s0 + (s1 - s0) * i / 5))
inn = out = 0
for v in r["report"].get("violations") or []:
    if v.get("type") not in LG.CONFLICT_TYPES or v["type"] == "track_dangling":
        continue
    its = v.get("items") or []
    if not any(i.get("uuid") in bad and netof.get(i.get("uuid")) in lanenets and i.get("uuid") not in lock for i in its):
        continue
    p = its[0].get("pos") or {}
    near = min((math.hypot(p.get("x", 1e9) - s[0], p.get("y", 1e9) - s[1]) for s in samples), default=1e9)
    if near < 1.2:
        inn += 1
    else:
        out += 1
print("clashes of unlocked lane-net copper: in a..c stretch", inn, "elsewhere", out)
