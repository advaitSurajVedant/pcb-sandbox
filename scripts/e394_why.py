"""E394 debug: why does a via not fit at a dropped end? usage: e394_why.py in.dsn"""
import sys, re, math, collections
sys.path.insert(0, ".")
import router.fr_keepout.snap_ends as S
t = open(sys.argv[1]).read()
pads, vias = S._pads(t)
print(re.findall(r'\n    \(via ("[^"]+"|\S+)\)', t)[:2], re.findall(r'\(clearance (\d+)\)', t)[:2])
c = collections.Counter()
for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ("[^"]+"|[^\s()]+)', t):
    v = [float(a) for a in m.group(3).split()]
    nn = m.group(4).strip('"')
    for i in (0, len(v) - 2):
        for p in pads.get(nn, []):
            if math.hypot(p[0] - v[i], p[1] - v[i + 1]) < 10 and p[2] and m.group(1) not in p[2]:
                near = [(n2, round(math.hypot(q[0] - p[0], q[1] - p[1]))) for n2, ps in pads.items() if n2 != nn for q in ps if math.hypot(q[0] - p[0], q[1] - p[1]) < 900]
                c[len(near)] += 1
                if sum(c.values()) < 4:
                    print(nn, p, near[:4])
print(dict(c))
