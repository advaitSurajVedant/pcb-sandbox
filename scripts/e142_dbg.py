import sys, collections
sys.path.insert(0, "scripts")
import e142_plan as P
B = P.B
rows, seg, bi = B.find_bundles(sys.argv[1])
cu = bi["layers"]; print(cu)
nets = bi["nets"]
for r in rows:
    for n in r["nets"][:4]:
        i = nets.index(n)
        print(r["a"], r["b"], n, [(p[6], round(p[0]), round(p[1])) for p in bi["pads"] if p[7] == i][:6])
