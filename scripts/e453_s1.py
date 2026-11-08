"""E453 s1: straight-entry gap bend vs E448 dogleg, karabas-nano, bend table (plan time, no router run).
usage: PCB_E448=1 [PCB_E453=1] python3 scripts/e453_s1.py karabas-nano <tag>  -> runs/builder/e453/<tag>.json"""
import sys, os, math, json
os.environ["PCB_E448"] = "1"
board, tag = sys.argv[1], sys.argv[2]
src = open('scripts/e448_search.py').read().split("rows, out = [],")[0]
exec(compile(src, 'e448_search_head', 'exec'), globals())
import numpy as np
from router.fr_keepout import lanes as L, lane_ribbon_lay as LR
from router.bundle_core import model as M
path = INP[board]
b = pcbnew.LoadBoard(path)
pads = [p for f in b.GetFootprints() for p in f.Pads()]
tomm = lambda v: v / 1e6
rows = []


def pad_of(rect):
    for pd in pads:
        bb = pd.GetBoundingBox()
        if abs(tomm(bb.GetLeft()) - rect[0]) < 0.02 and abs(tomm(bb.GetTop()) - rect[1]) < 0.02 and abs(tomm(bb.GetRight()) - rect[2]) < 0.02:
            return pd
    return None


def shape_dist(a, bb, pd, layer):
    n = max(2, int(math.dist(a, bb) / 0.02))
    pts = np.array([(a[0] + (bb[0] - a[0]) * t / n, a[1] + (bb[1] - a[1]) * t / n) for t in range(n + 1)])
    return float(LR._poly_dist(LR._padpoly(pd, layer), pts).min())


orig_v = M.Checker.violations
cur = {}


def viol(self, poly, layer, net, exempt=()):
    n = orig_v(self, poly, layer, net, exempt)
    cur['calls'] = cur.get('calls', 0) + 1
    if cur.get('armed'):
        cur['armed_calls'] = cur.get('armed_calls', 0) + 1
        cur['ex'] = (list(poly)[:4], list(cur['tri'])[:4])
    if cur.get("armed") and cur.get("tri") is not None and list(poly) == list(cur["tri"]):
        r = self.w / 2 + self.cp
        rect_hits = shape_hits = own = 0
        for a_, b_ in zip(poly, poly[1:]):
            for pi_, (rect, ly) in enumerate(self.pads):
                if ly and layer not in ly:
                    continue
                if self.padnet and self.padnet[pi_] == net:
                    continue
                if L.seg_rect(a_, b_, rect) < r:
                    pd = pad_of(rect)
                    if pd is not None and pd.GetNetname() == net:
                        own += 1
                        continue
                    rect_hits += 1
                    if pd is not None and shape_dist(a_, b_, pd, pcbnew.F_Cu if layer == "F.Cu" else pcbnew.B_Cu) < r:
                        shape_hits += 1
        rows.append(dict(var=cur.get('var'), m=cur["m"], T=cur["T"], net=net, layer=layer, viol=n, rect_hits=rect_hits, shape_hits=shape_hits, own=own,
                         tri=[[round(x, 3) for x in q] for q in poly]))
        cur["armed"] = False
    return n


M.Checker.violations = viol
f453 = os.environ.get("PCB_E453") == "1"
name = "_e453_bend" if f453 else "_e448_bend"
ob = getattr(L, name)


def bend(*a):
    res = ob(*a)
    cur.update(var=(a[7] if len(a) > 7 else None), armed=res[1] is not None, tri=res[1], m=[round(x, 2) for x in a[1]], T=[round(x, 2) for x in a[2]])
    if res[1] is None:
        rows.append(dict(var=cur.get('var'), m=cur["m"], T=cur["T"], nobend=True))
    return res


setattr(L, name, bend)
d, grid, rb, pitch = setup(path)
r = corridor.search(rb, grid, d["conns"], pitch, None, None, None)
res = draw.draw(d, rb, grid, r["placed"], d["conns"])
st = res[1] if len(res) > 1 and isinstance(res[1], dict) else {}
chk = [x for x in rows if "viol" in x]
dec = {}
for x in chk:
    dec.setdefault((tuple(x["m"]), x["layer"], round(x["T"][0] / 1.8), round(x["T"][1] / 1.8)), []).append(x)
ok_dec = sum(all(y["viol"] == 0 for y in v) for v in dec.values())
summ = dict(tag=tag, e453=f453, tried=len(chk), nobend=sum(1 for x in rows if x.get("nobend")), ok=sum(x["viol"] == 0 for x in chk),
            decisions=len(dec), decisions_all_ok=ok_dec, rect_pad_hits=sum(x["rect_hits"] for x in chk),
            shape_pad_hits=sum(x["shape_hits"] for x in chk), e448=st.get("e448"), why=st.get("e448_why"))
os.makedirs('runs/builder/e453', exist_ok=True)
summ['e453_why'] = dict(L.E453_WHY)
json.dump(dict(summary=summ, rows=rows), open(f'runs/builder/e453/{tag}.json', 'w'))
summ['dbg'] = dict(calls=cur.get('calls'), armed=cur.get('armed_calls'), ex=cur.get('ex'))
print(json.dumps(summ)[:300], json.dumps(summ['dbg'])[:600])
