f='router/core/ribpath.py'
s=open(f).read()
a=s.index('        bb = None')
b=s.index('        self.pads = {')
new='''        self.edge_segs = []
        for d in c.b.GetDrawings():
            if d.GetLayer() == pcbnew.Edge_Cuts and d.GetClass() != "PCB_TARGET":
                if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                    self.edge_segs.append((d.GetStart().x / MM, d.GetStart().y / MM, d.GetEnd().x / MM, d.GetEnd().y / MM))
                else:   # arcs, circles, rects: use the box sides
                    r = d.GetBoundingBox()
                    x0, y0, x1, y1 = r.GetX() / MM, r.GetY() / MM, r.GetRight() / MM, r.GetBottom() / MM
                    self.edge_segs += [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
        xs = [v for s_ in self.edge_segs for v in (s_[0], s_[2])] or [0.0, 10.0]
        ys = [v for s_ in self.edge_segs for v in (s_[1], s_[3])] or [0.0, 10.0]
        self.x0, self.y0 = min(xs) - 1, min(ys) - 1
        self.nx = int((max(xs) - min(xs) + 2) / G) + 2
        self.ny = int((max(ys) - min(ys) + 2) / G) + 2
'''
s=s[:a]+new+s[b:]
# remove the second edge_segs build
a=s.index('        self.edge_segs = []\n        for d in c.b.GetDrawings():\n            if d.GetLayer() == pcbnew.Edge_Cuts and d.GetClass() != "PCB_TARGET":\n                r = d')
b=s.index('        for p in c.pads:')
s=s[:a]+s[b:]
open(f,'w').write(s)
