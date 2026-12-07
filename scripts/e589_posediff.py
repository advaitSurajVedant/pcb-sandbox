import re, sys


def poses(p):
    t = open(p).read()
    d = {}
    for blk in re.split(r'\n\t?\(footprint ', t)[1:]:
        m = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
        r = re.search(r'"Reference" "([^"]+)"', blk)
        if m and r:
            d[r.group(1)] = (float(m.group(1)), float(m.group(2)), float(m.group(3) or 0))
    return d


a = poses(sys.argv[1])
b = poses(sys.argv[2])
diff = [r for r in a if r in b and any(abs(x - y) > 0.01 for x, y in zip(a[r], b[r]))]
print(len(a), len(b), "moved", len(diff), diff[:10])
