import json
d = json.load(open("runs/builder/e513/split.json"))
def key(o):
    return (o["net"], tuple(o["a"]), tuple(o["b"]))
tab = {}
for name, v in d.items():
    if "mppt" not in name:
        continue
    s, arm = name.split("-")[0], name.split("-")[1]
    for o in v["list"]:
        tab.setdefault(key(o), {}).setdefault(arm, set()).add(s)
real = []
for k, v in sorted(tab.items()):
    r, p = sorted(v.get("rings", [])), sorted(v.get("plain", []))
    flag = len(r) >= 2 and len(p) == 0
    if flag:
        real.append(k)
    print(k[0], k[1], k[2], "rings", r, "plain", p, "REAL" if flag else "")
print("REAL", len(real))
# P8000 class split
for arm in ("plain", "rings"):
    for s in ("s0", "s1", "s2"):
        v = d[f"{s}-{arm}-P8000_WDC_Emulator_P8000_WDC_Emulator"]
        print(arm, s, v["n"], v["classes"], [o["net"] for o in v["list"] if o["class"] != "wires"])
