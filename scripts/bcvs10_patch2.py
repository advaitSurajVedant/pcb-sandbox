p = 'router/bundle_core/model.py'
s = open(p).read()
s = s.replace('''    for a, b in zip(poly, poly[1:]):
        for rect, ly in self.pads:
            if ly and layer not in ly:
                continue
''', '''    for a, b in zip(poly, poly[1:]):
        sx0, sx1 = (a[0], b[0]) if a[0] <= b[0] else (b[0], a[0])
        sy0, sy1 = (a[1], b[1]) if a[1] <= b[1] else (b[1], a[1])
        lx0, ly0, hx1, hy1 = sx0 - r, sy0 - r, sx1 + r, sy1 + r
        for rect, ly in self.pads:
            if rect[0] > hx1 or rect[2] < lx0 or rect[1] > hy1 or rect[3] < ly0:
                continue  # exact: distance >= r outside the segment box grown by r
            if ly and layer not in ly:
                continue
''', 1)
open(p, 'w').write(s)
