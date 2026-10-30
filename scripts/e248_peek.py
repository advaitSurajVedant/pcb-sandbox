"""E248: show segments near a point. usage: e248_peek.py <dir> x y"""
import json
import math
import sys

d, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
bd = json.load(open(d + "/plan/plan.json"))["bundles"]


def ds(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


for k, w in enumerate(bd):
    dp = w.get("dpts") or []
    for i, (u, v) in enumerate(zip(dp, dp[1:])):
        if ds((x, y), u[:2], v[:2]) < 0.15:
            print(k, w["bundle"], w["nets"][0], i, [round(c, 2) for c in u], [round(c, 2) for c in v], w.get("lane_idx"), len(dp))
