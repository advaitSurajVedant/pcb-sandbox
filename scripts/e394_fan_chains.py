import sys, os, json, collections
sys.path.insert(0, ".")
os.environ["PCB_E394_FANOUT"] = "1"
from router.fr_keepout.snap_ends import snap_dsn
o, s = snap_dsn(open("runs/builder/e392/karabas-with.dsn").read())
c = collections.Counter(x[0] for x in s["stubs"])
print(len(c), dict(c))
done = {(x[0], round(x[2]), round(x[3])) for x in s["stubs"]}
for k, v in s["fan_why"].items():
    n, rest = k.split("@")
    x, y = rest.split(",")
    if (n, int(x), int(y)) not in done:
        print("FAIL", k, v)
