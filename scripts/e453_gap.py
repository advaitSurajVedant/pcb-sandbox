"""For E453 rows that still hit pads: is the real pad-to-pad gap wide enough for one trace (w + 2*cp)?"""
import json, sys, os, math
os.environ["PCB_E448"] = "1"
src = open('scripts/e448_search.py').read().split("rows, out = [],")[0]
exec(compile(src, 'h', 'exec'), globals())
from router.fr_keepout import lanes as L
d, grid, rb, pitch = setup(INP['karabas-nano'])
ck = L.Checker(d)
need = ck.w + 2 * ck.c
rows = [x for x in json.load(open('runs/builder/e453/e453.json'))['rows'] if 'viol' in x]
import collections
seg=collections.Counter()
res = {"fail_pad": 0, "gap_too_narrow": 0, "gap_wide_enough": 0, "no_flank": 0}
for x in rows:
    if not x['rect_hits']:
        continue
    res["fail_pad"] += 1
    r_ = ck.w / 2 + ck.c
    for si, (a_, b_) in enumerate(zip(x['tri'], x['tri'][1:])):
        if any(L.seg_rect(a_, b_, rc) < r_ for pi_, (rc, ly) in enumerate(ck.pads)):
            seg[si] += 1
    pin, pout = x['tri'][1], x['tri'][2]
    ux, uy = pout[0] - pin[0], pout[1] - pin[1]
    Ln = math.hypot(ux, uy) or 1
    ux, uy = ux / Ln, uy / Ln
    nx, ny = -uy, ux
    c = ((pin[0] + pout[0]) / 2, (pin[1] + pout[1]) / 2)
    lat = lambda P: (P[0] - c[0]) * nx + (P[1] - c[1]) * ny
    lon = lambda P: (P[0] - c[0]) * ux + (P[1] - c[1]) * uy
    lo, hi = -9e9, 9e9
    for rect, ly in ck.pads:
        cs = [(rect[0], rect[1]), (rect[2], rect[1]), (rect[2], rect[3]), (rect[0], rect[3])]
        ls = [lon(q) for q in cs]
        if min(ls) > Ln / 2 or max(ls) < -Ln / 2:
            continue
        la = [lat(q) for q in cs]
        if max(la) <= 0.0:
            lo = max(lo, max(la))
        elif min(la) >= 0.0:
            hi = min(hi, min(la))
    if lo < -9e8 or hi > 9e8:
        res["no_flank"] += 1
    elif hi - lo < need:
        res["gap_too_narrow"] += 1
    else:
        res["gap_wide_enough"] += 1
res["need_mm"] = round(need, 3)
res["seg_hit"]=dict(seg)
print(json.dumps(res))
