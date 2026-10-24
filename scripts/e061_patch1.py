"""One-off patch: outline support in spaces.py / core.py."""
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "router/bundle_core"
s = (B / "spaces.py").read_text()
s = s.replace('def __init__(self, d, layers=("F.Cu", "B.Cu"), pads=None):',
              'def __init__(self, d, layers=("F.Cu", "B.Cu"), pads=None, outline=None):')
s = s.replace("            self.blk[L] = m\n", "            self.blk[L] = m\n        if outline:\n"
              "            edge = self._outline_blocked(outline, c)\n            for L in self.layers:\n"
              "                self.blk[L] |= edge\n")
s = s.replace('        for x1_, y1_, x2_, y2_ in d.get("edges", ()):',
              '        for x1_, y1_, x2_, y2_ in ([] if outline else d.get("edges", ())):')
s = s.replace("    def _polygon(self, pts, layers, grow):", '''    def _outline_blocked(self, polys, c):
        from PIL import Image, ImageDraw
        im = Image.new("1", (self.nx, self.ny), 0)
        dr = ImageDraw.Draw(im)
        for q in polys:
            dr.polygon([(self._ix(x), self._iy(y)) for x, y in q["outer"]], fill=1)
            for h in q["holes"]:
                dr.polygon([(self._ix(x), self._iy(y)) for x, y in h], fill=0)
        inside = ndi.binary_erosion(np.array(im, bool), structure=_disc(c / self.res), border_value=0)
        return ~inside

    def _polygon(self, pts, layers, grow):''', 1)
s = s.replace("class Spaces:", '''def outline_from_board(path):
    """KiCad's own board polygon [{outer, holes}] (the call the scorer uses); None when the outline does not close."""
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    ps = pcbnew.SHAPE_POLY_SET()
    if not b.GetBoardPolygonOutlines(ps):
        return None

    def pts(ch):
        return [(ch.CPoint(j).x / 1e6, ch.CPoint(j).y / 1e6) for j in range(ch.PointCount())]
    return [{"outer": pts(ps.Outline(i)), "holes": [pts(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]}
            for i in range(ps.OutlineCount())]


class Spaces:''', 1)
(B / "spaces.py").write_text(s)
c = (B / "core.py").read_text()
c = c.replace("Spaces(d, pads=pads_)", "Spaces(d, pads=pads_, outline=outl_)")
c = c.replace("    pads_ = spaces.pads_from_board(path)\n",
              "    pads_ = spaces.pads_from_board(path)\n    outl_ = spaces.outline_from_board(path)\n")
(B / "core.py").write_text(c)
