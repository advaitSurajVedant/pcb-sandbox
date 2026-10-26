"""E145 step 1: one row per signal net of each learning-corpus board (features from the unrouted board, labels from the
designer's copper), then the plain rules scored on val+test. Writes runs/builder/e145/table.jsonl and s1.json."""
import json, sys, time, math
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
OUT = Path("runs/builder/e145"); OUT.mkdir(parents=True, exist_ok=True)
split = json.load(open("runs/builder/e076/splits.json"))
part = {}
for k in ("train", "val", "test"):
    for b in split[k]:
        part[b] = "train" if k == "train" else "eval"
root = Path.home() / "pcb-data/pcbench"


def crossings(seg):
    """per net: number of other-net ratsnest lines its straight lines cross."""
    n = len(seg)
    if n < 2 or n > 4000:
        return None
    a = np.array([[s[0], s[1], s[2], s[3]] for s in seg]); net = np.array([s[4] for s in seg])
    cnt = {}
    for i in range(n):
        x1, y1, x2, y2 = a[i]
        d1 = (x2 - x1) * (a[:, 1] - y1) - (y2 - y1) * (a[:, 0] - x1)
        d2 = (x2 - x1) * (a[:, 3] - y1) - (y2 - y1) * (a[:, 2] - x1)
        e1 = (a[:, 2] - a[:, 0]) * (y1 - a[:, 1]) - (a[:, 3] - a[:, 1]) * (x1 - a[:, 0])
        e2 = (a[:, 2] - a[:, 0]) * (y2 - a[:, 1]) - (a[:, 3] - a[:, 1]) * (x2 - a[:, 0])
        hit = (d1 * d2 < 0) & (e1 * e2 < 0) & (net != net[i])
        cnt[net[i]] = cnt.get(net[i], 0) + int(hit.sum())
    return cnt


def board_rows(name):
    inp = root / name / "unrouted.kicad_pcb"
    raw = Path("runs/fixtures") / name / "raw.kicad_pcb"
    rows, seg, bi = B.find_bundles(inp)
    d = A.parse_board(raw)
    nl = len(d["layers"]); last = nl - 1
    planes = set()
    for v in A._planes(d).values():
        planes |= set(v)
    keep_nets, bsize = {}, {}
    for r in rows:
        for nm in r["nets"]:
            keep_nets[nm] = 1
        for nm in {bi["nets"][i] for i in r["all_items"]}:
            bsize[nm] = max(bsize.get(nm, 0), r["n"])
    cr = crossings(seg)
    ncon = len(seg)
    # designer copper per net
    lay, mm, via = {}, {}, {}
    for t in d["tracks"]:
        nm = d["nets"][t[6]]; lay.setdefault(nm, set()).add(t[5])
        mm.setdefault(nm, {}); mm[nm][t[5]] = mm[nm].get(t[5], 0) + math.hypot(t[2] - t[0], t[3] - t[1])
    for ar in d["arcs"]:
        nm = d["nets"][ar[2]]; lay.setdefault(nm, set()).add(ar[0])
    for v in d["vias"]:
        nm = d["nets"][v[4]]; via[nm] = via.get(nm, 0) + 1
    pads = {}
    for p in bi["pads"]:
        if p[7]:
            pads.setdefault(bi["nets"][p[7]], []).append(p)
    nsegs = {}
    for s in seg:
        nsegs[bi["nets"][s[4]]] = nsegs.get(bi["nets"][s[4]], 0) + 1
    netidx = {nm: i for i, nm in enumerate(bi["nets"])}
    out = []
    for nm, ps in pads.items():
        if len(ps) < 2 or nm in planes or nm not in lay:
            continue   # one pad, designer plane net, or no designer wire (zone-only): no label
        xs = [p[0] for p in ps]; ys = [p[1] for p in ps]
        top = sum(1 for p in ps if p[6] & 1); bot = sum(1 for p in ps if (p[6] >> last) & 1)
        th = sum(1 for p in ps if p[8] > 0)
        common = [s for s, f in (("top", all(p[6] & 1 for p in ps)), ("bottom", all((p[6] >> last) & 1 for p in ps))) if f]
        tot = {"top": 0.0, "inner": 0.0, "bottom": 0.0}
        for li, v in mm.get(nm, {}).items():
            tot["top" if li == 0 else "bottom" if li == last else "inner"] += v
        main = max(tot, key=lambda k: tot[k]) if sum(tot.values()) > 0 else None
        if main is None:
            main = "top" if 0 in lay[nm] else "bottom" if last in lay[nm] else "inner"
        out.append({"board": name, "split": part[name], "net": nm, "pads": len(ps), "pads_top": top, "pads_bottom": bot,
                    "th_share": round(th / len(ps), 3), "span_mm": round(math.hypot(max(xs) - min(xs), max(ys) - min(ys)), 2),
                    "bbox_w": round(max(xs) - min(xs), 2), "bbox_h": round(max(ys) - min(ys), 2),
                    "in_bundle": nm in bsize, "bundle_size": bsize.get(nm, 0), "order_one_layer": nm in keep_nets,
                    "common_side": common, "crossings": None if cr is None else cr.get(netidx[nm], 0), "layers": nl,
                    "board_conns": ncon, "label_one_layer": len(lay[nm]) == 1 and not via.get(nm), "label_vias": via.get(nm, 0),
                    "label_nlayers": len(lay[nm]), "label_main": main})
    return out


def bal(rows, pred, key="label_one_layer"):
    tp = sum(1 for r in rows if r[key] and pred(r)); fn = sum(1 for r in rows if r[key] and not pred(r))
    tn = sum(1 for r in rows if not r[key] and not pred(r)); fp = sum(1 for r in rows if not r[key] and pred(r))
    tpr = tp / max(tp + fn, 1); tnr = tn / max(tn + fp, 1)
    return {"bal_acc": round((tpr + tnr) / 2, 4), "tpr": round(tpr, 4), "tnr": round(tnr, 4), "predicted_yes": tp + fp}


t0 = time.time()
allrows, failed, nb = [], [], {"train": 0, "eval": 0}
f = open(OUT / "table.jsonl", "w")
for fx in sorted(Path("runs/fixtures").iterdir()):
    n = fx.name
    if n not in part or not (fx / "raw.kicad_pcb").exists() or not (root / n / "unrouted.kicad_pcb").exists():
        continue
    try:
        rs = board_rows(n)
    except Exception as e:   # noqa
        failed.append({"board": n, "error": str(e)[:80]}); continue
    if rs:
        nb[part[n]] += 1
    for r in rs:
        f.write(json.dumps(r) + "\n")
    allrows += rs
f.close()
ev = [r for r in allrows if r["split"] == "eval"]; tr = [r for r in allrows if r["split"] == "train"]


def pick(r):
    return "top" if r["pads_top"] >= r["pads_bottom"] else "bottom"


rules = {"order_test": lambda r: r["order_one_layer"],
         "all_pads_one_side": lambda r: bool(r["common_side"]),
         "one_side_and_bundle": lambda r: bool(r["common_side"]) and r["in_bundle"]}
res = {"rows": {"train": len(tr), "eval": len(ev)}, "boards": nb, "failed": failed[:10], "n_failed": len(failed),
       "base_rate": {"train": round(sum(r["label_one_layer"] for r in tr) / max(len(tr), 1), 4),
                     "eval": round(sum(r["label_one_layer"] for r in ev) / max(len(ev), 1), 4)},
       "rules_eval": {k: bal(ev, v) for k, v in rules.items()},
       "rules_train": {k: bal(tr, v) for k, v in rules.items()}}
one = [r for r in ev if r["label_one_layer"]]
res["layer_pick_eval"] = {"side_most_pads_acc_on_one_layer_nets": round(sum(pick(r) == r["label_main"] for r in one) / max(len(one), 1), 4),
                          "side_most_pads_acc_all_nets": round(sum(pick(r) == r["label_main"] for r in ev) / max(len(ev), 1), 4),
                          "n_one_layer": len(one), "main_share": {k: round(sum(r["label_main"] == k for r in ev) / max(len(ev), 1), 3) for k in ("top", "inner", "bottom")}}
res["s"] = round(time.time() - t0)
(OUT / "s1.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res)[:1500])
