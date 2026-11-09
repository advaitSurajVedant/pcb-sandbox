"""E478 s4: plan copper survival per stage. Counts the plan's 100 fix wires + 24 vias by coordinates (endpoint<0.01, same layer)
and mm of plan centerline covered by same-net same-layer copper (<=0.05 from a track centerline). Writes runs/builder/e478/s4/stage.json"""
import json, re, sys, math, importlib.util
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("autopsy", R/"tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
plan = json.load(open(R/"data/trunks-e478/1efb10c525127ea8.json"))
PS = [s for s in plan["segments"] if s.get("type") == "fix"]; PV = plan["vias"]
W = R/"runs/builder/e478/s3/work/B-aleste"
def pds(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.dist(p, (a[0]+t*dx, a[1]+t*dy))
def measure(tr, vs, layname):
    # tr: list of (a,b,layer,net); vs: list of (x,y)
    nw = 0; mm = 0.0; tot = 0.0
    for s in PS:
        a, b = tuple(s["a"]), tuple(s["b"]); L = math.dist(a, b); tot += L
        same = [t for t in tr if t[2] == s["layer"] and t[3].endswith(s["net"].split("/")[-1])]
        if any((math.dist(a, t[0]) < .01 and math.dist(b, t[1]) < .01) or (math.dist(a, t[1]) < .01 and math.dist(b, t[0]) < .01) for t in same): nw += 1
        n = max(2, int(L/0.05)+1); c = 0
        for i in range(n):
            p = (a[0]+(b[0]-a[0])*i/(n-1), a[1]+(b[1]-a[1])*i/(n-1))
            if any(pds(p, t[0], t[1]) <= 0.05 for t in same): c += 1
        mm += L*c/n
    nv = sum(1 for v in PV if any(math.dist((v["x"], v["y"]), p) < .05 for p in vs))
    return nw, round(mm, 1), nv, round(tot, 1)
out = {}
def fromboard(path):
    b = ap.parse_board(path); nm = b["nets"]; cu = b.get("copper") or ["F.Cu", "B.Cu"]
    tr = [((t[0], t[1]), (t[2], t[3]), cu[t[5]] if t[5] < len(cu) else "?", nm[t[6]]) for t in b["tracks"] if nm[t[6]].endswith(("KK0", "KK1", "KK2"))]
    vs = [(v[0], v[1]) for v in b["vias"] if nm[v[4]].endswith(("KK0", "KK1", "KK2"))]
    return tr, vs
for f in sorted((W/"stages").glob("*.kicad_pcb")) + [W/"routed.kicad_pcb"]:
    out[f.stem] = measure(*fromboard(f), None)
# ses
txt = open(W/"fr-work/board.ses").read()
tr = []; vs = []
for m in re.finditer(r'\(net "([^"]+)"(.*?)\n      \)\n', txt, re.S):
    pass
i = 0
for m in re.finditer(r'^\s{6}\(net "([^"]+)"', txt, re.M):
    st = m.end(); nx = re.search(r'^\s{6}\(net "', txt[st:], re.M); blk = txt[st: st+(nx.start() if nx else len(txt)-st)]
    if not m.group(1).endswith(("KK0", "KK1", "KK2")): continue
    for w in re.finditer(r'\(path (\S+) \d+\s+([-\d\s]+)\)', blk):
        n = [int(x)/10000 for x in w.group(2).split()]; pts = [(n[k], -n[k+1]) for k in range(0, len(n), 2)]
        for k in range(len(pts)-1): tr.append((pts[k], pts[k+1], w.group(1), m.group(1)))
    for v in re.finditer(r'\(via \S+ (-?\d+) (-?\d+)', blk): vs.append((int(v.group(1))/10000, -int(v.group(2))/10000))
out["ses"] = measure(tr, vs, None)
json.dump(out, open(R/"runs/builder/e478/s4/stage.json", "w"), indent=1)
print("stage | wires/100 | mm covered | vias/24 | plan mm")
for k, v in out.items(): print(k, *v)
