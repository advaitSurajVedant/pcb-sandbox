import json, sys, time
import numpy as np
sys.path.insert(0, ".")
from router.learn.corridor.prior import Prior
from router.learn.corridor.via_sites import model_via, plain_via, pick, G
C = "runs/builder/e076/corpus/"
sp = json.load(open("runs/builder/e076/splits.json"))["test"]
pr = Prior("runs/builder/e076/train/t1/model.pt", "cpu")
def found(ch, tiles):
    return sum(1 for v in ch if any(max(abs(v[0]-a), abs(v[1]-b)) <= 1 for a, b in tiles))
per = {}; tn = tp = tot = nets = 0
for b in sp:
    try: d = np.load(C + b + ".npz")
    except FileNotFoundError: continue
    if not len(d["x"]): continue
    x, y = d["x"], d["y"][:, 2]
    keep = [i for i in range(len(x)) if y[i].any()]
    if not keep: continue
    P = model_via(pr, x[keep])
    fm = fp = n = 0
    for j, i in enumerate(keep):
        ch = [tuple(t) for t in np.argwhere(y[i])]
        k = len(ch)
        fm += found(ch, pick(P[j], k)); fp += found(ch, pick(plain_via(x[i]), k)); n += k
    per[b] = dict(vias=n, nets=len(keep), network=fm / n, plain=fp / n)
    tn += fm; tp += fp; tot += n; nets += len(keep)
res = dict(network=tn / tot, plain=tp / tot, vias=tot, nets=nets, boards=len(per), diff_pts=100 * (tn - tp) / tot, per_board=per)
json.dump(res, open("runs/builder/e084/a/check.json", "w"), indent=1)
print(f"network {100*res['network']:.1f}% plain {100*res['plain']:.1f}% vias {tot} nets {nets} boards {len(per)}")
