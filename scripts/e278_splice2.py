"""one-off: lane offsets from a Douglas-Peucker simplified centreline instead of the cell staircase"""
from pathlib import Path
R = Path(__file__).resolve().parents[1]
p = R / "router/fr_keepout/lane_ribbon_lay.py"
s = p.read_text()
s = s.replace("def main():", '''def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    L = math.hypot(x2 - x1, y2 - y1) or 1e-9
    dm, im = -1, 0
    for i in range(1, len(pts) - 1):
        d = abs((x2 - x1) * (y1 - pts[i][1]) - (x1 - pts[i][0]) * (y2 - y1)) / L
        if d > dm:
            dm, im = d, i
    if dm <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:im + 1], tol)[:-1] + simplify(pts[im:], tol)


def offset_pts(P, off):
    segs = []
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        L = math.hypot(bx - ax, by - ay) or 1e-9
        nx, ny = -(by - ay) / L, (bx - ax) / L
        segs.append(((ax + nx * off, ay + ny * off), (bx + nx * off, by + ny * off)))
    pts = [segs[0][0]]
    for s1, s2 in zip(segs, segs[1:]):
        (x1, y1), (x2, y2) = s1; (x3, y3), (x4, y4) = s2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-9:
            pts.append(s1[1]); continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        pts.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    pts.append(segs[-1][1])
    return pts


def main():''', 1)
old_a = "                    runs_ = corners(list(zip(cand, ds_)))\n"
assert old_a in s
s = s.replace(old_a, "                    P_ = simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)\n")
old_b = s[s.index("                    dx, dy = DIRS[runs_[0][2]]"):s.index("                    if valid(polys")]
new_b = '''                    nx, ny = -(P_[1][1] - P_[0][1]), P_[1][0] - P_[0][0]
                    nn = math.hypot(nx, ny) or 1e-9; nx, ny = nx / nn, ny / nn
                    ax0, ay0 = P_[0]
                    uw2 = sorted(uw, key=lambda u: (u[0][0] - ax0) * nx + (u[0][1] - ay0) * ny)
                    polys = [offset_pts(P_, (k - (n - 1) / 2) * pe) for k in range(n)]
'''
s = s.replace(old_b, new_b)
s = s.replace("path, lay, runs, ds, uw = cand, layer, runs_, ds_, uw2", "path, lay, ds, uw = cand, layer, ds_, uw2")
s = s.replace("                    ds_ = path_dirs(cand)\n", "                    ds_ = path_dirs(cand)\n")
p.write_text(s)
