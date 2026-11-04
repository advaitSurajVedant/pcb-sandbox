p = "router/fr_keepout/e338_replay.py"
s = open(p).read()
s = s.replace("from scipy.ndimage import binary_dilation\n", "import numpy as np\nfrom scipy.ndimage import binary_dilation\n\nSEEN = set()\n")
s = s.replace("    tot = 0.0\n", '''    m_ = w / 2 + clr - 0.03
    bx = {}
    for L in lay:
        bx[L] = np.array([[C["tomm"](b.GetLeft()) - m_, C["tomm"](b.GetRight()) + m_, C["tomm"](b.GetTop()) - m_, C["tomm"](b.GetBottom()) + m_]
                          for b in (pd.GetBoundingBox() for pd in C["allpads"] if pd.IsOnLayer(L) and pd.GetNetCode() not in skip)]).reshape(-1, 4)
    exact = 0.0
    tot = 0.0
''')
s = s.replace("        ne, fe, p, q = u\n", "        _, _, p, q = u\n        if p.GetNetname() in SEEN:\n            continue\n        SEEN.add(p.GetNetname())\n")
s = s.replace("            m = max(2, int(ln / (G / 2)))\n", "            m = max(2, int(ln / (G / 2)))\n            B = bx[L]\n")
s = s.replace("                tot += ln / m\n", '''                tot += ln / m
                px, py = x1 + (x2 - x1) * (t + .5) / m, y1 + (y2 - y1) * (t + .5) / m
                if len(B) and np.logical_and.reduce([B[:, 0] < px, px < B[:, 1], B[:, 2] < py, py < B[:, 3]]).any():
                    exact += ln / m
''')
s = s.replace('blocked_edge_mm=round(blk["edge"], 1),', 'blocked_edge_mm=round(blk["edge"], 1), exact_mm=round(exact, 1),')
open(p, "w").write(s)
p = "router/e338_lay_search.py"
s = open(p).read()
s = s.replace('edge_mm=round(sum(x["blocked_edge_mm"] for x in rp), 1),', 'edge_mm=round(sum(x["blocked_edge_mm"] for x in rp), 1), exact_mm=round(sum(x["exact_mm"] for x in rp), 1),')
open(p, "w").write(s)
