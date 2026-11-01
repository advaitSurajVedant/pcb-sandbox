"""E306: split karabas's FR-lane other-net clashes by lane copper in board.dsn or not; raw ses crossing."""
import collections, json, re, sys, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr
from router.fr_keepout.legalize import seg_key
D = ROOT / "runs/builder/e299b/karabas"; O = ROOT / "runs/builder/e306"
O.mkdir(parents=True, exist_ok=True)
inp = D / "input.kicad_pcb"
def uu(p): return {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(p)) if geom.uuid_of(c)}
base = uu(inp)
rk = {seg_key(c) for c in sexpr.parse_file(D/"stages/01-ribbons.kicad_pcb") if seg_key(c) and geom.uuid_of(c) not in base}
imp = D/"stages/02-import.kicad_pcb"; t = sexpr.parse_file(imp); nm = geom.netmap(t)
fix = []
for m in re.finditer(r"\(wire \(path (\S+) \d+\s+([^)]*)\)\(net (\S+)\)\(type fix\)", (D/"fr-work/board.dsn").read_text()):
    v = [float(x) for x in m.group(2).split()]
    fix.append((m.group(1), m.group(3), [(v[i]/1000, -v[i+1]/1000) for i in range(0, len(v), 2)]))
def sd(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    s = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-ax-s*dx, py-ay-s*dy)
def near(p, layer):
    return any(l == layer and any(sd(p, a, b) <= 0.05 for a, b in zip(pts, pts[1:])) for l, n, pts in fix)
segs = {}
for c in geom.copper(t):
    u = geom.uuid_of(c); k = seg_key(c)
    if u: segs[u] = (c, geom.net_of(c, nm), (k in rk) and u not in base)
r = drc.run(imp, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
rows = []
for v in r["report"]["violations"]:
    if v.get("type") != "shorting_items": continue
    its = [i["uuid"] for i in v["items"] if i.get("uuid") in segs]
    lanes = [u for u in its if segs[u][2]]; frs = [u for u in its if not segs[u][2]]
    if len(lanes) != 1 or len(frs) != 1 or segs[lanes[0]][1] == segs[frs[0]][1]: continue
    c = segs[lanes[0]][0]; pts = geom.end_points(c); lay = geom.layers_of(c)[0]
    n = 20
    sm = [(pts[0][0]+(pts[1][0]-pts[0][0])*i/n, pts[0][1]+(pts[1][1]-pts[0][1])*i/n) for i in range(n+1)]
    ind = sum(near(p, lay) for p in sm)/(n+1)
    rows.append(dict(lane=segs[lanes[0]][1], fr=segs[frs[0]][1], layer=lay, len=round(math.dist(*pts), 3), in_dsn=round(ind, 2)))
ses = (D/"fr-work/board.ses").read_text()
sw = collections.defaultdict(list)
body = ses[ses.find("network_out"):]
for m in re.finditer(r'\(net "?([^"\s)]+)"?\s', body):
    pass
cur = None
for line in body.splitlines():
    m = re.match(r'\s*\(net "?([^"\s)]+)"?\s*$', line)
    if m: cur = m.group(1); continue
    m = re.match(r'\s*\(path (\S+) (\d+)', line)
    if m and cur: layer = m.group(1); pts = []; coll = True; continue
    m = re.match(r'\s*(-?\d+) (-?\d+)\s*$', line)
    if m and cur: pts.append((int(m.group(1))/10000, -int(m.group(2))/10000)); continue
    if line.strip() == ")" and cur and 'pts' in dir() and pts:
        sw[cur].append((layer, pts)); pts = []
def segdist(p, q, a, b):
    return min(sd(p, a, b), sd(q, a, b), sd(a, p, q), sd(b, p, q))
for x in rows:
    x["raw_cross"] = None
    if x["in_dsn"] >= 0.5:
        best = 9
        for l, n, pts in fix:
            if n != x["lane"] or l != x["layer"]: continue
            for l2, p2 in sw.get(x["fr"], []):
                if l2 != l: continue
                for a, b in zip(pts, pts[1:]):
                    for p, q in zip(p2, p2[1:]): best = min(best, segdist(p, q, a, b))
        x["raw_cross"] = best < 0.25; x["min_d"] = round(best, 3)
tot = len(rows); present = [x for x in rows if x["in_dsn"] >= 0.5]
out = dict(total=tot, absent=tot-len(present), present=len(present), raw_cross=sum(1 for x in present if x["raw_cross"]),
           absent_len=round(sum(x["len"] for x in rows if x["in_dsn"] < 0.5), 2), rows=rows)
json.dump(out, open(O/"table.json", "w"))
print({k: v for k, v in out.items() if k != "rows"}, len(sw), len(fix))
print(collections.Counter((x["in_dsn"] >= .5, x["raw_cross"]) for x in rows))
print(collections.Counter(round(x["in_dsn"], 1) for x in rows))
