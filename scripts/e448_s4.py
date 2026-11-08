"""E448 s4: per-gap lay, flag off vs on. usage: PCB_E448=0|1 python3 scripts/e448_s4.py <board> (draws). Informational."""
import sys, os, math, json, time
board = sys.argv[1]
src = open('scripts/e448_search.py').read().split("rows, out = [],")[0]
exec(compile(src, 'e448_search_head', 'exec'), globals())
path = INP[board]
T0 = time.time()
d, grid, rb, pitch = setup(path)
r = corridor.search(rb, grid, d["conns"], pitch, None, None, None)
res = draw.draw(d, rb, grid, r["placed"], d["conns"])
lanes, st = res[0], (res[1] if len(res) > 1 else {})
if not isinstance(st, dict):
    st = {}
e = st.get("e448", {})
placed = {p["group"]: p for p in r["placed"]}
pooled = [p for p in r["placed"] if p.get("assign")]
made = {}
for ln in lanes:
    made.setdefault(ln["conn"], []).append(ln)


def laid_all(gi):
    return all(c in made for c in rb[gi]["conns"])


def dense(pl):
    out = []
    for a, b in zip(pl, pl[1:]):
        L = math.dist(a, b)
        m = max(1, int(L / 0.5))
        out += [(a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m) for t in range(m + 1)]
    return out


def sbs(polys):
    tot = 0.0
    for i, pl in enumerate(polys):
        others = [q for j, o in enumerate(polys) if j != i for q in dense(o)]
        for a, b in zip(pl, pl[1:]):
            L = math.dist(a, b)
            m = max(1, int(L / 0.5))
            for t in range(m):
                pt = (a[0] + (b[0] - a[0]) * (t + .5) / m, a[1] + (b[1] - a[1]) * (t + .5) / m)
                if others and min(math.dist(pt, q) for q in others) <= 1.6 * pitch:
                    tot += L / m
    return tot


ingap = 0
for p in pooled:
    g = e.get(p["group"])
    n = len(rb[p["group"]]["conns"])
    if g and g["drawn"] == n and g["bent"] == g["need"] and laid_all(p["group"]):
        ingap += 1
anybent = sum(1 for p in pooled if e.get(p["group"], {}).get("bent", 0) > 0)
tot = 0.0
for gi in placed:
    cs = rb[gi]["conns"]
    if len(cs) >= 2 and laid_all(gi):
        tot += sbs([made[c][0]["poly"] for c in cs])
b = pcbnew.LoadBoard(path)
fps = {f.GetReference(): [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in f.Pads()] for f in b.GetFootprints()}
netof = {c["id"]: c["net"] for c in d["conns"]}
net_g = {}
for gi, g in enumerate(rb):
    for cid in g["conns"]:
        net_g[netof[cid]] = gi
far = near = 0
for s in [x for x in S if x['board'] == board]:
    gi = net_g.get(s['net'])
    if gi is None or gi not in placed or not laid_all(gi):
        far += 1
        continue
    pads = fps[s['fp']]
    cx = sum(p[0] for p in pads) / len(pads)
    cy = sum(p[1] for p in pads) / len(pads)
    rad = max(math.dist((cx, cy), p) for p in pads)
    pts = [q for c in rb[gi]["conns"] for ln in made[c] for q in dense(ln["poly"])]
    dn = min(min(math.dist(p, q) for q in pts) for p in pads)
    if dn <= grid.cell * 1.5 + 0.5 * rad:
        near += 1
    else:
        far += 1
rep = dict(board=board, flag=os.environ.get('PCB_E448', '0'), placed=len(r["placed"]), left=len(r["left"]),
           pooled_decisions=len(pooled), pooled_all_trunks_in_gap=ingap, pooled_any_bent=anybent,
           groups_laid=sum(1 for gi in placed if laid_all(gi)), lanes=len(lanes),
           lanes_gap=sum(1 for l in lanes if l.get("gap")), sbs_mm=round(tot, 1), far=far, near=near,
           samples=far + near, secs=round(time.time() - T0), why=st.get('e448_why'), lead=os.environ.get('PCB_E448_LEAD', '1'))
json.dump(rep, open('runs/builder/e448/s4_%s_f%s%s.json' % (board, rep['flag'], '' if rep['lead'] == '1' else '_L' + rep['lead']), 'w'))
print(json.dumps(rep))
