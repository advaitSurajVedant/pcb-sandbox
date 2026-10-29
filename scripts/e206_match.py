"""E206: is Aleste 0/80 a designer-via matching bug? Compare raw vs input pad frames; nearest designer via to each open's pad midpoint."""
import json
import math
import sys

sys.path.insert(0, "tools")
import autopsy as A  # noqa: E402

for bid, fx in (("pcbench__Aleste-520EX_aleste", "Aleste-520EX_aleste"), ("pcbench__kitspace_PSLab", "kitspace_PSLab")):
    d = json.load(open(f"runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/{bid}.json"))
    inp = A.parse_board(d["input"])
    raw = A.parse_board(f"runs/fixtures/{fx}/raw.kicad_pcb")
    ip = sorted((p[0], p[1]) for p in inp["pads"])[:3]
    rp = sorted((p[0], p[1]) for p in raw["pads"])[:3]
    print(bid, "pads in/raw", len(inp["pads"]), len(raw["pads"]), ip, rp)
    dv = {}
    for v in raw["vias"]:
        if v[4] is not None:
            dv.setdefault(raw["nets"][v[4]], []).append((v[0], v[1]))
    ds = []
    for o in [o for o in d["list"] if o["class"] == "via"][:40]:
        vs = dv.get(o["net"])
        if not vs:
            continue
        mx, my = (o["a"][0] + o["b"][0]) / 2, (o["a"][1] + o["b"][1]) / 2
        ds.append(round(min(math.hypot(mx - v[0], my - v[1]) for v in vs), 1))
    print(" mid->nearest designer via (mm):", ds[:20])
