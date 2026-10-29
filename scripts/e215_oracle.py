"""E215: per bundle, the share of the designer's middle copper length on each layer.
usage: e215_oracle.py one <input.kicad_pcb> <designer raw> <out.json>
       e215_oracle.py all [workers]   (split boards, by author: labels in runs/builder/e215/labels.jsonl)"""
import importlib.util, json, math, sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)


def shares(inp, des):
    bi = A.parse_board(Path(inp))
    seg_in = A.ratsnest(bi, max_pads=5000)
    found = A.find_bundles(bi, inp, seg_in)
    d = A.parse_board(Path(des))
    by = A._segs_by_net(d)
    out = []
    for bd in found:
        pa, pb = bd["pitch_a"], bd["pitch_b"]
        sh, tot = {}, 0.0
        for nm in bd["nets"]:
            for s in by.get(nm, []):
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                n = max(1, int(L / 0.25))
                for k in range(n):
                    x, y = s[0] + (s[2] - s[0]) * (k + 0.5) / n, s[1] + (s[3] - s[1]) * (k + 0.5) / n
                    if min(math.hypot(x - e[0], y - e[1]) for e in bd["ends_a"]) < 2 * pa:
                        continue
                    if min(math.hypot(x - e[0], y - e[1]) for e in bd["ends_b"]) < 2 * pb:
                        continue
                    ln = d["layers"][s[5]] if 0 <= s[5] < len(d["layers"]) else str(s[5])
                    sh[ln] = sh.get(ln, 0.0) + L / n
                    tot += L / n
        ea = bd["ends_a"]; eb = bd["ends_b"]
        ca = (sum(e[0] for e in ea) / len(ea), sum(e[1] for e in ea) / len(ea))
        cb = (sum(e[0] for e in eb) / len(eb), sum(e[1] for e in eb) / len(eb))
        out.append({"nets": bd["nets"], "wires": bd["wires"], "mid_mm": round(tot, 1),
                    "share": {k: round(v / tot, 3) for k, v in sh.items()} if tot > 0 else {},
                    "dx": round(cb[0] - ca[0], 2), "dy": round(cb[1] - ca[1], 2), "dist": round(math.dist(ca, cb), 2),
                    "pitch_a": pa, "pitch_b": pb, "order": bd["order"]})
    return out


def dirlay(des):
    """per layer, mm of designer copper running horizontal (|dx|>|dy|) and vertical; H layer = higher horizontal share"""
    d = A.parse_board(Path(des))
    hv = {}
    for tr in d["tracks"]:
        ln = d["layers"][tr[5]] if 0 <= tr[5] < len(d["layers"]) else None
        if ln not in ("F.Cu", "B.Cu"):
            continue
        dx, dy = abs(tr[2] - tr[0]), abs(tr[3] - tr[1])
        h = hv.setdefault(ln, [0.0, 0.0])
        if dx > dy:
            h[0] += math.hypot(dx, dy)
        else:
            h[1] += math.hypot(dx, dy)
    fr = {k: v[0] / max(v[0] + v[1], 1e-9) for k, v in hv.items()}
    hl = max(fr, key=fr.get)
    return {"H": hl, "V": [k for k in fr if k != hl][0] if len(fr) > 1 else hl, "hfrac": fr}


if sys.argv[1] == "one":
    r = shares(sys.argv[2], sys.argv[3])
    Path(sys.argv[4]).write_text(json.dumps({"bundles": r, "dir": dirlay(sys.argv[3])}))
    print(json.dumps(dirlay(sys.argv[3])))
    print(len(r), "bundles;", sum(1 for x in r if x["share"]), "with middle copper")
else:
    from concurrent.futures import ProcessPoolExecutor
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = [n for k in ("train", "val", "test") for n in sp[k]]
    split = {n: k for k in ("train", "val", "test") for n in sp[k]}
    names = [n for n in names if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()
             and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]

    def job(n):
        try:
            return n, shares(Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb", "runs/fixtures/%s/raw.kicad_pcb" % n)
        except Exception as e:
            return n, str(e)[:80]

    out = Path("runs/builder/e215"); out.mkdir(parents=True, exist_ok=True)
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    nb = nl = 0
    with open(out / "labels.jsonl", "w") as f, ProcessPoolExecutor(w) as ex:
        for n, r in ex.map(job, names):
            if isinstance(r, str):
                print("skip", n, r); continue
            for x in r:
                nb += 1
                nl += bool(x["share"])
                f.write(json.dumps(dict(x, board=n, split=split[n])) + "\n")
    print(json.dumps({"boards": len(names), "bundles": nb, "with_label": nl}))
