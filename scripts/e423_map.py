"""E423: ascii map of the near-pad grid around one end pad. usage: python3 scripts/e423_map.py <pslab|poncho> <net> <end 0|1> [half mm]"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.finish.near_pad import NearFinisher
B = {"poncho": "ponchoeduciaaiot_ponchoeduciaaiot", "pslab": "kitspace_PSLab"}
AUT = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % B[sys.argv[1]])))
F = NearFinisher(str(ROOT / AUT["routed"]), str(ROOT / AUT["input"]))
o = [x for x in AUT["list"] if x["net"] == sys.argv[2]][0]
e = o["a"] if sys.argv[3] == "0" else o["b"]
k = F.idx[o["net"]]
C, big = F.combined(o)
pd = F.A._pad_at(F.pads_of[k], *e)
half = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
sym = {}
names = {v: n for n, v in F.idx.items()}
L = [i for i in range(F.nl) if pd[6] & (1 << i)][0]
print("layer", F.b["layers"][L], "pad", [round(x, 3) for x in pd[:6]], "grid g", round(C.g, 3))
cy, cx = C.cell(pd[0], pd[1])
r = int(half / C.g)
step = max(1, int(float(sys.argv[5] if len(sys.argv) > 5 else 0.05) / C.g))
for y in range(cy - r, cy + r + 1, step):
    row = ""
    for x in range(cx - r, cx + r + 1, step):
        v = int(C.full[L][y, x])
        if v == 0:
            ch = "."
        elif v == k:
            ch = "o"
        elif v == -1:
            ch = "#"
        else:
            ch = sym.setdefault(v, chr(ord("a") + len(sym) % 26))
        row += ch
    print(row)
print({s: names.get(v) for v, s in sym.items()})
