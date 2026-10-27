"""E165 step 1 summary -> runs/builder/e165/s1.json"""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
pool = json.load(open(root / "runs/builder/e164/pool.json"))


def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def sp(a, b):
    if len(a) < 3:
        return None
    ra, rb = rank(a), rank(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    d = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return c / d if d else None


per, rl, rc, ro, sc, so = {}, [], [], [], [], []
half = 0
for p in pool:
    b = p["board"]
    e = json.load(open(root / "runs/builder/e165" / (b + ".json")))
    n164 = json.load(open(root / "runs/builder/e164" / b / "nets.json"))
    nets = e["nets"]
    ks = list(nets)
    lab = [nets[k]["label"] for k in ks]
    cr = [nets[k]["cross"] for k in ks]
    pos = sum(1 for x in lab if x > 0) / max(1, len(lab))
    half += pos >= 0.5
    hs = sorted(((v["harm"], k) for k, v in n164.items() if v["harm"] > 0), reverse=True)[:10]
    row = {"laid": len(ks), "share_pos": round(pos, 2), "complete": e["done"] == e["laid"]}
    if hs:
        top = {k for _, k in hs}
        tl = set(sorted(ks, key=lambda k: -nets[k]["label"])[:10])
        tc = set(sorted(ks, key=lambda k: (-nets[k]["cross"], -n164.get(k, {}).get("pads", 0)))[:10])
        to = set(sorted(n164, key=lambda k: (-n164[k]["cross"], -n164[k]["pads"]))[:10])
        row.update(recall_label=round(len(top & tl) / len(top), 2), recall_copper_cross=round(len(top & tc) / len(top), 2),
                   recall_e164_cross=round(len(top & to) / len(top), 2))
        rl.append(row["recall_label"])
        rc.append(row["recall_copper_cross"])
        ro.append(row["recall_e164_cross"])
    s = sp(lab, cr)
    if s is not None:
        sc.append(s)
        row["spearman_copper_cross"] = round(s, 2)
    s2 = sp(lab, [n164.get(k, {}).get("cross", 0) for k in ks])
    if s2 is not None:
        so.append(s2)
    per[b] = row


def m(a):
    return round(sum(a) / len(a), 3) if a else None


res = {"boards": len(pool), "boards_half_nets_positive": half, "boards_with_blamed": len(rl), "recall10_label": m(rl),
       "recall10_copper_cross": m(rc), "recall10_e164_cross": m(ro), "spearman_label_vs_copper_cross": m(sc),
       "spearman_label_vs_e164_cross": m(so), "per_board": per}
ok = half >= 20 and rl and m(rl) >= 0.675 and sc and m(sc) <= 0.6
res["rule"] = "GO" if ok else "STOP"
json.dump(res, open(root / "runs/builder/e165/s1.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "per_board"}))
