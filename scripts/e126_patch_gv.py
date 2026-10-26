"""One-off: add --via-spots plain|learned to router/finish/grouped_vias.py (E126)."""
p = "router/finish/grouped_vias.py"
s = open(p).read()
n = 0


def rep(a, b):
    global s, n
    assert a in s, a[:40]
    s = s.replace(a, b, 1)
    n += 1


rep("""    g = F.g
    x0, x1 = min(p[0], q[0]) - band, max(p[0], q[0]) + band
    y0, y1 = min(p[1], q[1]) - band, max(p[1], q[1]) + band
    (cy0, cx0), (cy1, cx1) = g.cell(x0, y0), g.cell(x1, y1)
    win = (cy0, cy1, cx0, cx1)
    ok =""", """    if CHOOSER is not None and CUR is not None:     # E126 --via-spots learned
        return CHOOSER(F, k, p, q, band, limit, near, CUR)
    g = F.g
    x0, x1 = min(p[0], q[0]) - band, max(p[0], q[0]) + band
    y0, y1 = min(p[1], q[1]) - band, max(p[1], q[1]) + band
    (cy0, cx0), (cy1, cx1) = g.cell(x0, y0), g.cell(x1, y1)
    win = (cy0, cy1, cx0, cx1)
    ok =""")
rep("LEARNED = None      # E084", "CHOOSER = None      # E126: learned via-spot chooser (router.learn.viaspot.chooser.chooser); None = plain rule\nCUR = None          # the connection being solved (set in _solve)\nLEARNED = None      # E084")
rep("    band = _band(c)\n    for plan in plan_options(c, F.nl):", "    global CUR\n    CUR = c\n    band = _band(c)\n    for plan in plan_options(c, F.nl):")
rep('site_score="plain", log=print):\n    t0 = time.time()\n    global LEARNED\n',
    'site_score="plain", log=print, via_spots="plain"):\n    t0 = time.time()\n    global LEARNED, CHOOSER\n'
    '    if via_spots == "learned":\n        from router.learn.viaspot.chooser import chooser\n        CHOOSER = chooser\n    else:\n        CHOOSER = None\n')
rep('    ap.add_argument("--budget", type=float, default=500.0)',
    '    ap.add_argument("--via-spots", choices=["plain", "learned"], default="plain")\n    ap.add_argument("--budget", type=float, default=500.0)')
rep("a.budget, a.site_score)", "a.budget, a.site_score, via_spots=a.via_spots)")
open(p, "w").write(s)
print("ok", n)
