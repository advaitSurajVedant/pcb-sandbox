from pathlib import Path
p = Path(__file__).resolve().parents[1] / "router/fr_keepout/e204_vias.py"
v = p.read_text()
v = v.replace('''def _legal(x, y, r, net, pads, nets, placed, clr, bbox, edge):
''', '''EDGES = []  # E207: Edge.Cuts line segments (x1, y1, x2, y2) of the board, set by build() in wires mode


def _edge_segs(txt):
    out = []
    for m in re.finditer(r"\\(gr_line\\s+\\(start ([-\\d.]+) ([-\\d.]+)\\)\\s+\\(end ([-\\d.]+) ([-\\d.]+)\\)(.*?)\\(layer \\"Edge.Cuts\\"\\)", txt, re.S):
        if ")\\n\\t(gr_" not in m.group(5):
            out.append(tuple(float(m.group(i)) for i in range(1, 5)))
    return out


def _seg_dist(x, y, s):
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - x1 - t * dx, y - y1 - t * dy)


def _legal(x, y, r, net, pads, nets, placed, clr, bbox, edge):
    if any(_seg_dist(x, y, s) < r + edge for s in EDGES):
        return False
''', 1)
v = v.replace('    rng = random.Random(seed)\n', '    EDGES[:] = _edge_segs(txt) if nets == "wires" else []\n    rng = random.Random(seed)\n', 1)
p.write_text(v)
