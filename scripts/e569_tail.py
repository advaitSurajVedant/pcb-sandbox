"""E569: per tail open of v73, free mm2 connected to each pad (pad layers, no vias) at the finisher gap and at the autopsy (board) gap; zones over the pad.
usage: python3 scripts/e569_tail.py -> runs/builder/e569/tail.json"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
import pcbnew  # noqa: E402

RUNS = [("P8000", "t1"), ("Balthazar", "q1"), ("poncho", "q1"), ("pwm", "q1"), ("nunchuk", "q1")]
KEY = {"P8000": "P8000", "Balthazar": "Balthazar", "poncho": "poncho", "pwm": "pwm-2420", "nunchuk": "Nunchuk"}
out = []
for short, suite in RUNS:
    d = ROOT / ("runs/autopsy/fr-keepout@v73-e14-%s/dev-v2-rs2" % suite)
    f = [x for x in d.glob("*.json") if KEY[short] in x.name and x.name != "summary.json"][0]
    A = json.load(open(f))
    if not A["list"]:
        print(short, "no opens"); continue
    F = MF.Finisher(str(ROOT / A["routed"]), str(ROOT / A["input"]))
    fin = F.rules["clearance"]
    pro = (ROOT / A["routed"]).with_suffix(".kicad_pro")
    classes = {}
    if pro.exists():
        ns = json.loads(pro.read_text()).get("net_settings", {})
        classes = {c["name"]: c.get("clearance") for c in ns.get("classes", [])}
    zb = pcbnew.LoadBoard(str(ROOT / A["routed"]))
    dp = A.get("designer")
    db = pcbnew.LoadBoard(str(ROOT / dp)) if dp and (ROOT / dp).exists() else None
    for o in A["list"]:
        k = F.idx[o["net"]]
        w = round(o["width"], 4)
        row = {"board": short, "net": o["net"], "cause": o["class"], "width": w, "autopsy_clr": A["rules"]["clearance"],
               "finisher_clr": fin, "classes": classes, "ends": []}
        for e in (o["a"], o["b"]):
            pd = F.A._pad_at(F.pads_of.get(k, ()), *e)
            res = {"pad": [round(pd[0], 2), round(pd[1], 2)]}
            for tag, clr in (("fin", fin), ("own", A["rules"]["clearance"])):
                gr = F.A.Grid(F.b, clr, w, max(F.rules["via"], F.vsize), F.rules["edge_clearance"])
                best = 0.0
                for L in range(F.nl):
                    if not pd[6] & (1 << L):
                        continue
                    ok = (gr.full[L] == 0) | (gr.full[L] == k)
                    lab, n = ndimage.label(ok)
                    cy, cx = gr.cell(pd[0], pd[1]); r = int(0.8 / gr.g)
                    sub = lab[max(cy - r, 0):cy + r + 1, max(cx - r, 0):cx + r + 1]
                    for i in [i for i in np.unique(sub) if i]:
                        best = max(best, float((lab == i).sum()) * gr.g * gr.g)
                res[tag + "_mm2"] = round(best, 1)
            v = pcbnew.VECTOR2I(pcbnew.FromMM(pd[0]), pcbnew.FromMM(pd[1]))
            for tag, b in (("ours", zb), ("designer", db)):
                if b is None:
                    continue
                zs = []
                for z in b.Zones():
                    if z.GetIsRuleArea() or not z.GetBoundingBox().Contains(v):
                        continue
                    zs.append("%s@%s" % (z.GetNetname(), ",".join(b.GetLayerName(l) for l in z.GetLayerSet().Seq())))
                res["zones_" + tag] = zs
            row["ends"].append(res)
        out.append(row)
        print(short, o["net"], o["class"], w, fin, A["rules"]["clearance"], [(r["fin_mm2"], r["own_mm2"]) for r in row["ends"]])
Path(ROOT / "runs/builder/e569").mkdir(parents=True, exist_ok=True)
json.dump(out, open(ROOT / "runs/builder/e569/tail.json", "w"), indent=1)
