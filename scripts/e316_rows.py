"""E316 step 1: designer via-row labels per bundle + headroom table (binned majority vs first-crossing rule).
usage: e316_rows.py [workers] [max_boards] -> runs/builder/e316/rows.json, table.json   (informational)
Label per bundle: has_row = 3+ distinct bundle nets with vias linked within 2.5 pitches (component), position t =
centroid projection on part-a -> part-b centre line (fraction of length). Rule: row at first crossing of another
bundle's straight line (fraction along own line from a), else none."""
import importlib.util, json, math, random, statistics, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
OUT = Path("runs/builder/e316")


def segx(p1, p2, p3, p4):
    d = (p2[0] - p1[0]) * (p4[1] - p3[1]) - (p2[1] - p1[1]) * (p4[0] - p3[0])
    if abs(d) < 1e-9:
        return None
    t = ((p3[0] - p1[0]) * (p4[1] - p3[1]) - (p3[1] - p1[1]) * (p4[0] - p3[0])) / d
    u = ((p3[0] - p1[0]) * (p2[1] - p1[1]) - (p3[1] - p1[1]) * (p2[0] - p1[0])) / d
    return t if 0 < t < 1 and 0 < u < 1 else None


def one(n):
    try:
        spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
        A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        found = [b for b in found if len(b["ends_a"]) >= 3 and len(b["nets"]) == len(b["ends_a"])]
        if not found:
            return n, []
        raw = A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n))
        vias_by = {}
        for v in raw["vias"]:
            if v[4]:
                vias_by.setdefault(raw["nets"][v[4]], []).append((v[0], v[1]))
        lines = []
        for b in found:
            w = len(b["ends_a"])
            c = lambda e: (sum(p[0] for p in e) / w, sum(p[1] for p in e) / w)
            lines.append((c(b["ends_a"]), c(b["ends_b"])))
        out = []
        for i, b in enumerate(found):
            ca, cb = lines[i]
            L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            if L < 1.0:
                continue
            pit = max(0.5, min(b["pitch_a"], b["pitch_b"]))
            ux, uy = (cb[0] - ca[0]) / L, (cb[1] - ca[1]) / L
            vs = []
            for k, net in enumerate(b["nets"]):
                for v in vias_by.get(net, ()):
                    t = ((v[0] - ca[0]) * ux + (v[1] - ca[1]) * uy) / L
                    perp = abs(-(v[0] - ca[0]) * uy + (v[1] - ca[1]) * ux)
                    if -0.05 <= t <= 1.05 and perp <= 0.3 * L + 3 * pit * len(b["nets"]) ** 0.5 + 3:
                        vs.append((v[0], v[1], k, t))
            par = list(range(len(vs)))

            def fd(x):
                while par[x] != x:
                    par[x] = par[par[x]]; x = par[x]
                return x
            for a in range(len(vs)):
                for c2 in range(a + 1, len(vs)):
                    if vs[a][2] != vs[c2][2] and math.hypot(vs[a][0] - vs[c2][0], vs[a][1] - vs[c2][1]) <= 2.5 * pit:
                        par[fd(a)] = fd(c2)
            comp = {}
            for a in range(len(vs)):
                comp.setdefault(fd(a), []).append(vs[a])
            rows = [g for g in comp.values() if len({x[2] for x in g}) >= 3]
            ts = [sum(x[3] for x in g) / len(g) for g in rows]
            cr = sorted(t for j in range(len(found)) if j != i
                        for t in [segx(ca, cb, lines[j][0], lines[j][1])] if t is not None)
            w = len(b["nets"])
            out.append({"board": n, "has": int(bool(rows)), "t": (round(ts[0], 3) if ts else None), "nrows": len(rows),
                        "rule_has": int(bool(cr)), "rule_t": (round(cr[0], 3) if cr else None),
                        "f": (min(len(cr), 3), 0 if w < 5 else 1 if w < 10 else 2, 0 if L < 10 else 1 if L < 30 else 2)})
        return n, out
    except Exception as e:
        return n, {"error": str(e)[:200]}


def f1(rows, key):
    tp = sum(1 for r in rows if r["has"] and key(r)); fp = sum(1 for r in rows if not r["has"] and key(r))
    fn = sum(1 for r in rows if r["has"] and not key(r))
    return round(2 * tp / max(1, 2 * tp + fp + fn), 3)


def poserr(rows, pred):
    e = [abs(pred(r) - r["t"]) for r in rows if r["has"] and r["t"] is not None and pred(r) is not None]
    return (round(statistics.mean(e), 3), len(e)) if e else (None, 0)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = [n for k in ("train", "val") for n in sp[k] if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()
             and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
    names = [n for n in names if not n.startswith("Aleste")][:cap]
    with ProcessPoolExecutor(workers) as ex:
        res = dict(ex.map(one, names, chunksize=4))
    rows = [r for v in res.values() if isinstance(v, list) for r in v]
    json.dump(rows, open(OUT / "rows.json", "w"))
    boards = sorted({r["board"] for r in rows})
    random.Random(316).shuffle(boards)
    held = set(boards[: len(boards) // 5])
    json.dump({"held": sorted(held), "train": sorted(set(boards) - held)}, open(OUT / "split.json", "w"))
    tr = [r for r in rows if r["board"] not in held]; he = [r for r in rows if r["board"] in held]
    cnt = {}
    for r in tr:
        cnt.setdefault(r["f"], []).append(r)
    maj = {k: (sum(x["has"] for x in v) * 2 > len(v)) for k, v in cnt.items()}
    med = {k: statistics.median([x["t"] for x in v if x["has"] and x["t"] is not None] or [0.5]) for k, v in cnt.items()}
    gm = sum(r["has"] for r in tr) * 2 > len(tr)
    gt = statistics.median([r["t"] for r in tr if r["has"] and r["t"] is not None] or [0.5])
    mh = lambda r: maj.get(r["f"], gm)
    mt = lambda r: med.get(r["f"], gt)
    nrows = sum(r["nrows"] for r in rows)
    brd_rows = len({r["board"] for r in rows if r["has"]})
    tab = {"boards_ok": len(boards), "boards_err": sum(1 for v in res.values() if isinstance(v, dict)),
           "bundles": len(rows), "bundles_with_row": sum(r["has"] for r in rows), "via_rows": nrows, "boards_with_row": brd_rows,
           "n_train": len(tr), "n_held": len(he), "held_pos": sum(r["has"] for r in he),
           "f1_rule_held": f1(he, lambda r: r["rule_has"]), "f1_bin_held": f1(he, mh),
           "f1_rule_train": f1(tr, lambda r: r["rule_has"]), "f1_bin_train": f1(tr, mh),
           "poserr_rule_held": poserr(he, lambda r: r["rule_t"]), "poserr_bin_held": poserr(he, mt),
           "poserr_rule_all": poserr(rows, lambda r: r["rule_t"]), "poserr_bin_all": poserr(rows, mt)}
    json.dump(tab, open(OUT / "table.json", "w"), indent=1)
    for k, v in tab.items():
        print(k, v)
