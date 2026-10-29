"""E206 step 4: same as e206_offline targets but board = INPUT (no routed copper). Debug info on designer-via matching."""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
import e206_offline as E  # noqa: E402


def work(bid):
    import autopsy as A
    from router.finish import grouped_vias as G
    from router.learn.viaspot import chooser as C, data as D
    root = Path("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2")
    d = json.load(open(root / (bid + ".json")))
    opens = [o for o in d["list"] if o["class"] == "via"]
    b = A.parse_board(d["input"])
    rules = dict(A.board_rules(d["input"], None, routed=b))
    rules["clearance"] = G.effective_clearance(d["input"], d["input"], rules["clearance"])
    nl = len(b["layers"])
    idx = {n: i for i, n in enumerate(b["nets"])}
    pads_of = {}
    for p in b["pads"]:
        if p[7]:
            pads_of.setdefault(p[7], []).append(p)
    raw = A.parse_board(f"runs/fixtures/{E.TARGETS[bid]}/raw.kicad_pcb")
    dv = {}
    for v in raw["vias"]:
        if v[4] is not None:
            dv.setdefault(raw["nets"][v[4]], []).append((v[0], v[1]))
    fields = {}
    res = {"board": bid, "via_opens": len(opens), "scored": 0, "model": 0, "base": 0, "skipped": 0,
           "skip_why": {}, "vias_in_input": len(b["vias"]), "raw_vias": len(raw["vias"]), "dv_nets": len(dv),
           "open_nets_in_dv": sum(1 for o in opens if o["net"] in dv), "dists": []}

    def sk(w):
        res["skipped"] += 1
        res["skip_why"][w] = res["skip_why"].get(w, 0) + 1

    for o in opens:
        k = idx.get(o["net"])
        pa = A._pad_at(pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(pads_of.get(k, ()), *o["b"])
        vs = dv.get(o["net"])
        if k is None:
            sk("net")
            continue
        if pa is None or pb is None:
            sk("pad")
            continue
        if not vs:
            sk("nodv")
            continue
        w = round(o["width"], 3)
        if w not in fields:
            fields[w] = G.Field(b, rules, w)
        c = G.Conn(o, k, pa, pb, G.pad_layers(pa, nl), G.pad_layers(pb, nl))
        band = G._band(c)
        try:
            top = C.chooser(fields[w], k, c.a, c.b, band, 1, None, c)
            _, gy, gx, X_, Y_, _ = D.box_cells(fields[w], k, c.a, c.b, band)
        except Exception as e:  # noqa: BLE001
            sk("exc:" + type(e).__name__)
            continue
        if not top or len(X_) == 0:
            sk("notop")
            continue
        mx, my = (c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2
        j = int(np.argmin(np.hypot(X_ - mx, Y_ - my)))
        res["scored"] += 1
        dm = min(math.hypot(top[0][1] - v[0], top[0][2] - v[1]) for v in vs)
        res["model"] += int(dm <= E.R)
        res["base"] += int(min(math.hypot(X_[j] - v[0], Y_[j] - v[1]) for v in vs) <= E.R)
        res["dists"].append(round(dm, 2))
    res["dists"] = res["dists"][:12]
    return res


if __name__ == "__main__":
    with Pool(3) as p:
        rows = p.map(work, list(E.TARGETS), chunksize=1)
    json.dump(rows, open(E.OUT / "targets_input_raw.json", "w"), indent=1)
    for r in rows:
        print(json.dumps(r)[:600])
