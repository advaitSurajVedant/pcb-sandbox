"""E423 side item: whole-layer pours kept on v63 run 3 boards that still have opens: net, layer, power-looking net, open ends (other net) with a pad on that layer under it.
usage: python3 scripts/e423_pours.py -> runs/builder/e423/pours.json"""
import json, re, sys, glob
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import importlib.util
sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = A
sp.loader.exec_module(A)
PW = re.compile(r"^(/?\+?\d|.*(GND|VCC|VDD|VSS|V\+|\+\d|VBAT|AVDD|DVDD)).*", re.I)
rows = []
for f in sorted(glob.glob(str(ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__*.json"))):
    a = json.load(open(f))
    if not a.get("list"):
        continue
    b = A.parse_board(str(ROOT / a["routed"]))
    xs = [v for e in b["edges"] for v in e[0::2]]
    ys = [v for e in b["edges"] for v in e[1::2]]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    for z in b.get("zones") or []:
        zx, zy = z[2][0::2], z[2][1::2]
        if (max(zx) - min(zx)) < 0.9 * bw or (max(zy) - min(zy)) < 0.9 * bh:
            continue
        net = b["nets"][z[1]] if z[1] else ""
        ends = 0
        for o in a["list"]:
            if o["net"] == net:
                continue
            for e in (o["a"], o["b"]):
                pd = A._pad_at([p for p in b["pads"] if p[7] and b["nets"][p[7]] == o["net"]], *e)
                if pd and pd[6] & (1 << z[0]):
                    ends += 1
        rows.append({"board": Path(f).stem[9:], "opens": len(a["list"]), "net": net, "layer": b["layers"][z[0]],
                     "power": bool(PW.match(net)), "open_ends_on_layer": ends})
json.dump(rows, open(ROOT / "runs/builder/e423/pours.json", "w"), indent=1)
print(len(rows), "whole-layer pours on", len({r["board"] for r in rows}), "unclean boards;",
      sum(r["power"] for r in rows), "power-named;", sum(r["open_ends_on_layer"] for r in rows), "open ends under them")
for r in rows:
    print(r["board"][:28], r["net"][:14], r["layer"], r["power"], r["open_ends_on_layer"])
