import json, sys


def L(p):
    for l in open(p):
        if l.startswith('{"router"'):
            return json.loads(l)


a = L(sys.argv[1])
b = L(sys.argv[2])
for k in sorted(set(a) | set(b)):
    if a.get(k) != b.get(k):
        print(k, str(a.get(k))[:90], "|", str(b.get(k))[:90])
