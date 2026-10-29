import json, sys, collections
a = collections.Counter(v["type"] for v in json.load(open(sys.argv[1]))["violations"])
b = collections.Counter(v["type"] for v in json.load(open(sys.argv[2]))["violations"])
print("ribbons", dict(a), "input", dict(b), "new", {k: a[k] - b.get(k, 0) for k in a if a[k] != b.get(k, 0)})
