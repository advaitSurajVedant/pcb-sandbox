p = "router/e237_trace.py"
s = open(p).read()
s = s.replace("""def make_layfn""", '''CAP = {}
_astar = G.astar
_bm = G.build_masks


def _cap(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k):
    r = _astar(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k)
    CAP["last"] = (mw, nx, ny, s, g, G.H, r[0] is None)
    return r


def _bmc(ob, x0, y0, nx, ny, *a):
    CAP["org"] = (x0, y0)
    return _bm(ob, x0, y0, nx, ny, *a)


G.astar = _cap
G.build_masks = _bmc


def mask_walk(bd):
    """designer path sampled every 0.05 mm against the last search's mask: how much is masked, the first masked spot"""
    mw, nx, ny, s, g, H, failed = CAP["last"]
    x0, y0 = CAP["org"]
    tot = bad = 0
    first = None
    for u, v in zip(bd["dpts"], bd["dpts"][1:]):
        if (u[0], u[1]) == (v[0], v[1]):
            continue
        m = max(int(math.dist(u[:2], v[:2]) / 0.05), 1)
        for q in range(m + 1):
            x, y = u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m
            i, j = int(round((x - x0) / H)), int(round((y - y0) / H))
            if 0 <= i < nx and 0 <= j < ny:
                tot += 1
                if mw[u[2]][i * ny + j]:
                    bad += 1
                    if first is None:
                        first = [round(x, 2), round(y, 2), G.LAY[u[2]]]
    return dict(samples=tot, masked=bad, first=first, h=H)


def make_layfn''', 1)
s = s.replace('h_used=r.get("h_used"), wide=r.get("wide")))', 'h_used=r.get("h_used"), wide=r.get("wide"),\n                          mask=mask_walk(bd) if (r["laid"] == 0 and "org" in CAP and "last" in CAP) else None))')
open(p, "w").write(s)
