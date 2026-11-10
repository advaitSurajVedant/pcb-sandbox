"""E497 s3: if all 12 straight lines go on B.Cu with vias at the pad centres: min gap between lines and vias (informational)."""
import csv, math, itertools
rows = list(csv.DictReader(open('runs/builder/e497/s3_split.csv')))
L = [(r['net'], (float(r['a_x']), float(r['a_y'])), (float(r['b_x']), float(r['b_y']))) for r in rows]


def sd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    n = dx * dx + dy * dy
    t = 0 if n == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


worst = []
for x, y in itertools.combinations(L, 2):
    g = min(sd(x[1], y[1], y[2]), sd(x[2], y[1], y[2]), sd(y[1], x[1], x[2]), sd(y[2], x[1], x[2]))
    worst.append((round(g, 3), x[0], y[0]))
worst.sort()
print(worst[:4])
for n, a, c in L:
    print(n, a, c)
