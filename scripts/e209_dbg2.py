import json, sys
sys.path.insert(0, ".")
sys.path.insert(0, "router/core")
import ribbons as R
plan = json.load(open("runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB/plan.json"))
bd = plan["bundles"][int(sys.argv[1])]
n = bd["wires"]
ea, eb = bd["ends_a"], bd["ends_b"]
ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
raw = R.build_poly(bd, ca, cb, plan["grid"])
print("raw", [(round(x, 2), round(y, 2)) for x, y in raw])
raw = R.escape(raw, ea)
raw = R.escape(raw[::-1], eb)[::-1]
print("esc", [(round(x, 2), round(y, 2)) for x, y in raw])
print("clean", [(round(x, 2), round(y, 2)) for x, y in R.clean(raw)])
