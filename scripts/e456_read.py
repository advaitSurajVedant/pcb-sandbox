import re, sys, math, collections
W = sys.argv[1]
dsn = open(W + "/fr-work/p2-0.dsn").read()
for n in ("SPECIAL", "MAGIC", "TURBO", "KB5", "KB6"):
    ws = re.findall(r'\(wire \(path (\S+) (\d+)\s+([^)]*)\)\(net "?/?' + n + r'"?\)\(type (\w+)\)', dsn)
    L = 0
    for w in ws:
        v = list(map(float, w[2].split()))
        L += sum(math.dist(v[i:i + 2], v[i + 2:i + 4]) for i in range(0, len(v) - 2, 2)) / 1000
    print(n, len(ws), dict(collections.Counter(w[3] for w in ws)), "mm", round(L, 1))
