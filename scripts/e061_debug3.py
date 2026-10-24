import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from eval import structure  # noqa: E402

p = Path(sys.argv[1])
c, w = float(sys.argv[2]), float(sys.argv[3])
brd = structure.read_board(p)
area = structure.outlines([p])[str(p)]["area"]
print("area", area.geom_type, round(area.area, 1), area.bounds)
inner = area.buffer(-c)
items = [Polygon(poly).buffer(c) for poly, cu in brd["pads"] if "F.Cu" in cu]
free = inner.difference(unary_union(items))
us = free.buffer(-w / 2).buffer(w / 2)
parts = list(getattr(us, "geoms", [us]))
print("parts", len(parts), [round(q.area, 2) for q in sorted(parts, key=lambda q: -q.area)[:5]])
print(Point(125.98, 38.86).distance(unary_union(items)), area.contains(Point(125.98, 38.86)))
