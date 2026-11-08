"""E423: designer's minimum gap (mm) from its wire of the net to every other-net pad / track / via on that layer, within 2 mm of each sealed end pad.
usage: python3 scripts/e423_dgap.py <poncho|pslab> -> runs/builder/e423/dgap_<short>.json"""
import json, sys
from pathlib import Path
import pcbnew
ROOT = Path(__file__).resolve().parents[1]
B = {"poncho": ("ponchoeduciaaiot_ponchoeduciaaiot", ["GND"]), "pslab": ("kitspace_PSLab", ["MICout", "SDA", "SCL"])}
name, nets = B[sys.argv[1]]
A = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % name)))
b = pcbnew.LoadBoard(A["designer"])
mm = pcbnew.FromMM


def dist(s1, s2):
    lo, hi = 0, mm(2.0)
    if not s1.Collide(s2, hi):
        return 2.0
    while hi - lo > 500:
        mid = (lo + hi) // 2
        if s1.Collide(s2, mid):
            hi = mid
        else:
            lo = mid
    return round(pcbnew.ToMM(hi), 3)


out = {}
for o in A["list"]:
    if o["net"] not in nets:
        continue
    rows = []
    for e in (o["a"], o["b"]):
        c = pcbnew.VECTOR2I(mm(e[0]), mm(e[1]))
        mine = [t for t in b.GetTracks() if t.GetNetname() == o["net"] and t.HitTest(c, mm(0.6))]
        others = [it for it in list(b.GetTracks()) + list(b.GetPads()) if it.GetNetname() != o["net"]
                  and it.HitTest(c, mm(2.0))]
        best = (9, "")
        for t in mine:
            for it in others:
                if not it.IsOnLayer(t.GetLayer()):
                    continue
                d = dist(t.GetEffectiveShape(), it.GetEffectiveShape(t.GetLayer()) if it.GetClass() == 'PAD' else it.GetEffectiveShape())
                if d < best[0]:
                    best = (d, it.GetNetname() + ":" + it.GetClass())
        rows.append({"end": e, "designer_tracks_at_pad": len(mine), "min_gap_mm": best[0], "to": best[1]})
    out[o["net"]] = rows
    print(o["net"], rows, flush=True)
json.dump(out, open(ROOT / ("runs/builder/e423/dgap_%s.json" % sys.argv[1]), "w"), indent=1)
