"""E422: per open, what stands around each end pad (ours vs designer). usage: python3 scripts/e422_pin.py -> runs/builder/e422/pins.json"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import pcbnew
mm = pcbnew.ToMM
AUTD = ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/"
CASES = [("kitspace_PSLab", ["MICout", "AN4", "SDA", "SCL"]), ("ponchoeduciaaiot_ponchoeduciaaiot", ["GND"]),
         ("nunchuk_rf_hw_NunchukRF_V3", ["NRF_MOSI"])]


def pt(p):
    return (mm(p.x), mm(p.y))


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pad_at(b, p, net):
    best = None
    for f in b.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() != net:
                continue
            d = dist(pt(pd.GetPosition()), p)
            if best is None or d < best[0]:
                best = (d, pd, f)
    return best


def kind(t):
    return "via" if t.Type() == pcbnew.PCB_VIA_T else "trk"


def width(t):
    return t.GetWidth(t.GetLayer()) if t.Type() == pcbnew.PCB_VIA_T else t.GetWidth()


def info(b, p, net):
    d, pd, f = pad_at(b, p, net)
    pos = pt(pd.GetPosition())
    sz = pd.GetSize()
    out = {"pad": f.GetReference() + "-" + pd.GetNumber(), "pos": [round(pos[0], 3), round(pos[1], 3)], "dist_pt": round(d, 3),
           "size": [round(mm(sz.x), 3), round(mm(sz.y), 3)], "drill": round(mm(pd.GetDrillSize().x), 3)}
    near = []
    for q in b.GetPads():
        if q is pd or q.GetNetname() == net:
            continue
        dd = dist(pt(q.GetPosition()), pos)
        if dd < 1.6:
            near.append(("pad", q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), q.GetNetname(), round(dd, 2), round(mm(q.GetSize().x), 2)))
    tr = []
    for t in b.GetTracks():
        if t.GetNetname() == net:
            continue
        if kind(t) == "via":
            dd = dist(pt(t.GetPosition()), pos)
        else:
            dd = min(dist(pt(t.GetStart()), pos), dist(pt(t.GetEnd()), pos))
        if dd < 1.6:
            tr.append((kind(t), t.GetNetname(), round(dd, 2), round(mm(width(t)), 3), b.GetLayerName(t.GetLayer())))
    own = []
    for t in b.GetTracks():
        if t.GetNetname() != net:
            continue
        if kind(t) == "via":
            dd = dist(pt(t.GetPosition()), pos)
        else:
            dd = min(dist(pt(t.GetStart()), pos), dist(pt(t.GetEnd()), pos))
        if dd < 0.4 + max(mm(sz.x), mm(sz.y)) / 2:
            own.append((kind(t), round(mm(width(t)), 3), b.GetLayerName(t.GetLayer()), round(dd, 2)))
    zones = []
    for z in b.Zones():
        if z.GetNetname() == net:
            for l in z.GetLayerSet().Seq():
                try:
                    if z.HitTestFilledArea(l, pd.GetPosition()):
                        zones.append((z.GetNetname(), b.GetLayerName(l)))
                except Exception:  # noqa: BLE001
                    pass
    ebb = b.GetBoardEdgesBoundingBox()
    edge_d = min(pos[0] - mm(ebb.GetLeft()), mm(ebb.GetRight()) - pos[0], pos[1] - mm(ebb.GetTop()), mm(ebb.GetBottom()) - pos[1])
    out.update(near_pads=sorted(near, key=lambda x: x[3])[:6], near_trk=sorted(tr, key=lambda x: x[2])[:6], own=own[:6], zones=zones, bbox_edge_d=round(edge_d, 2))
    return out


res = {}
for short, nets in CASES:
    A = json.load(open(AUTD / ("pcbench__%s.json" % short)))
    ours = pcbnew.LoadBoard(str(ROOT / A["routed"]))
    des = pcbnew.LoadBoard(A["designer"])
    for o in A["list"]:
        if o["net"] not in nets:
            continue
        row = {"cause": o["class"], "blockers": o["blockers"], "w": o["width"], "ends": []}
        for e in (o["a"], o["b"]):
            row["ends"].append({"ours": info(ours, e, o["net"]), "designer": info(des, e, o["net"])})
        res[short + ":" + o["net"]] = row
json.dump(res, open(ROOT / "runs/builder/e422/pins.json", "w"), indent=1)
for k, r in res.items():
    print(k, r["cause"], r["w"])
    for e in r["ends"]:
        for s in ("ours", "designer"):
            i = e[s]
            print("  ", s, i["pad"], i["size"], "own", i["own"][:3], "trk", i["near_trk"][:2], "pads", [(x[1], x[3]) for x in i["near_pads"][:2]], "z", i["zones"][:2])
