# E474: pad gate on true pad shapes (E343 numpy helpers from router/fr_keepout/lane_ribbon_lay.py)
from router.fr_keepout.lane_ribbon_lay import _padpoly, _poly_dist
def pad_hit_true(net, lay, a, b, wd):
    m = wd / 2 + CLR - TOL
    k = max(2, int(math.dist(a, b) / 0.05))
    pts = np.array([(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)])
    for p in pads:
        if p.GetNetCode() == net or not p.IsOnLayer(lay): continue
        x0, y0, x1, y1 = pbox[id(p)]
        if max(a[0], b[0]) < x0 - m or min(a[0], b[0]) > x1 + m or max(a[1], b[1]) < y0 - m or min(a[1], b[1]) > y1 + m: continue
        if float(_poly_dist(_padpoly(p, lay), pts).min()) < m: return True
    return False
def via_pad_hit_true(net, p_):
    m = VD / 2 + CLR - TOL
    pt = np.array([p_])
    for p in pads:
        if p.GetNetCode() == net: continue
        x0, y0, x1, y1 = pbox[id(p)]
        if not (x0 - m <= p_[0] <= x1 + m and y0 - m <= p_[1] <= y1 + m): continue
        for lay in (FL, BL):
            if p.IsOnLayer(lay) and float(_poly_dist(_padpoly(p, lay), pt).min()) < m: return True
    return False
pad_hit = pad_hit_true; via_pad_hit = via_pad_hit_true
