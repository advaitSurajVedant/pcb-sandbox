"""E426: our pours (zones in routed not in input board) per unclean v63 run-3 board; net, layer, designer/starter zone, open ends with pad on that layer.
usage: python3 scripts/e426_pours.py -> runs/builder/e426/pours.json"""
import json, re, sys, glob
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import importlib.util
sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = A
sp.loader.exec_module(A)
PW = re.compile(r"^(/?\+?\d|.*(GND|VCC|VDD|VSS|V\+|\+\d|VBAT|AVDD|DVDD)).*", re.I)


def zs(b):
    return {(b["nets"][z[1]] if z[1] else "", b["layers"][z[0]]) for z in (b.get("zones") or [])}


rows = []
for f in sorted(glob.glob(str(ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__*.json"))):
    a = json.load(open(f))
    if not a.get("list"):
        continue
    b = A.parse_board(str(ROOT / a["routed"]))
    i = A.parse_board(str(ROOT / a["input"]))
    d = A.parse_board(a["designer"]) if Path(a["designer"]).exists() else None
    zi, zd = zs(i), (zs(d) if d else set())
    for net, lay in sorted(zs(b) - zi):
        li = b["layers"].index(lay)
        ends = 0
        whose = set()
        for o in a["list"]:
            if o["net"] == net:
                continue
            for e in (o["a"], o["b"]):
                pd = A._pad_at([p for p in b["pads"] if p[7] and b["nets"][p[7]] == o["net"]], *e)
                if pd and pd[6] & (1 << li):
                    ends += 1
                    whose.add(o["net"])
        rows.append({"board": Path(f).stem[9:], "opens": len(a["list"]), "net": net, "layer": lay,
                     "power": bool(PW.match(net)), "starter_zone": (net, lay) in zi,
                     "designer_zone": (net, lay) in zd, "designer_net_any_layer": net in {n for n, _ in zd},
                     "open_ends_on_layer": ends, "nets_hit": sorted(whose)})
Path(ROOT / "runs/builder/e426").mkdir(parents=True, exist_ok=True)
json.dump(rows, open(ROOT / "runs/builder/e426/pours.json", "w"), indent=1)
print(len(rows), "pours;", sum(not r["designer_zone"] for r in rows), "not designer;",
      sum(r["open_ends_on_layer"] for r in rows if not r["designer_zone"]), "ends under them")
for r in rows:
    print(r["board"][:24], r["net"][:16], r["layer"], r["power"], "D" if r["designer_zone"] else "-", r["open_ends_on_layer"])
