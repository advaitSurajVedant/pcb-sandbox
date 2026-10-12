"""pcb-lx9l [measure]: static features of the human placement vs placement-v4's, paired per board. No routing.
usage: python3 scripts/pool_pair_features.py  -> runs/builder/pool-pair-features/{groups.tsv,features.tsv,summary.json}
Dumps boards with /usr/bin/python3 pool_pair_features_dump.py (pcbnew); features are computed here (pure, tested)."""
import csv
import json
import math
import re
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/builder"
OUT = B / "pool-pair-features"
TABLE = B / "pool-ref-route/table.tsv"
V4DIRS = {"pool31": (B / "pool-v2-route", B / "pool-v2-route-b"), "b6": (B / "pool-v2-b6/v4", B / "pool-v2-b6/v4b")}
FEATS = ["f1", "f2", "f3", "f4", "f5", "f6"]


# ------------------------------------------------------------ pure features (data = dump dict)

def free_parts(data, fixed_refs):
    return [p for p in data["parts"] if p["ref"] not in fixed_refs]


def nets_pads(data):
    d = defaultdict(list)
    for p in data["pads"]:
        if p["net"]:
            d[p["net"]].append(p)
    return d


def hpwl(pads):
    xs = [p["x"] for p in pads]
    ys = [p["y"] for p in pads]
    return (max(xs) - min(xs)) + (max(ys) - min(ys))


def f1(data, nets=None):
    """total HPWL over nets with >= 2 pads; nets: restrict to this set of net names (f2)."""
    tot = 0.0
    for n, ps in nets_pads(data).items():
        if len(ps) >= 2 and (nets is None or n in nets):
            tot += hpwl(ps)
    return tot


def f3(data, fixed_refs):
    bs = [p["bbox"] for p in free_parts(data, fixed_refs) if p["bbox"]]
    if not bs or not data["area"]:
        return None
    w = max(b[2] for b in bs) - min(b[0] for b in bs)
    h = max(b[3] for b in bs) - min(b[1] for b in bs)
    return w * h / data["area"]


def rect_dist(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def f4(data, fixed_refs):
    """median over free parts of distance to the nearest OTHER part's courtyard (fixed parts are neighbours too)."""
    allp = [p for p in data["parts"] if p["bbox"]]
    ds = []
    for p in free_parts(data, fixed_refs):
        if not p["bbox"]:
            continue
        o = [rect_dist(p["bbox"], q["bbox"]) for q in allp if q is not p]
        if o:
            ds.append(min(o))
    return statistics.median(ds) if ds else None


def f5(data, fixed_refs):
    return sum(1 for p in free_parts(data, fixed_refs) if p["side"] == 1)


def f6(data, win=5.0, step=2.5):
    """largest number of distinct nets with a pad centre inside any win x win window (grid step) on one layer."""
    best = 0
    for layer in (0, 1):
        ps = [p for p in data["pads"] if p["net"] and layer in p["layers"]]
        if not ps:
            continue
        x0 = min(p["x"] for p in ps)
        y0 = min(p["y"] for p in ps)
        nx = int((max(p["x"] for p in ps) - x0) // step) + 1
        ny = int((max(p["y"] for p in ps) - y0) // step) + 1
        for i in range(nx):
            for j in range(ny):
                wx, wy = x0 + i * step, y0 + j * step
                s = {p["net"] for p in ps if wx <= p["x"] <= wx + win and wy <= p["y"] <= wy + win}
                best = max(best, len(s))
    return best


def features(data, fixed_refs, open_nets):
    return {"f1": f1(data), "f2": f1(data, open_nets), "f3": f3(data, fixed_refs), "f4": f4(data, fixed_refs),
            "f5": f5(data, fixed_refs), "f6": f6(data)}


def direction(feat, human, v4):
    """True when the stated direction holds on this board; None when not measurable."""
    if human is None or v4 is None:
        return None
    if feat == "f5":
        return human > v4
    return human < v4 and human <= 0.9 * v4


def separates(h_flags, n_flags):
    """3/4 or more of H and 1/3 or fewer of N hold (16/6 -> 12 and 2)."""
    h = [x for x in h_flags if x is not None]
    n = [x for x in n_flags if x is not None]
    if not h or not n:
        return False
    return sum(h) >= math.ceil(0.75 * len(h)) and sum(n) <= math.floor(len(n) / 3)


def open_nets_from_drc(drc):
    s = set()
    for it in drc.get("unconnected_items", []):
        for x in it.get("items", []):
            m = re.search(r"\[([^\]]*)\] of ", x.get("description", ""))
            if m:
                s.add(m.group(1))
    return s


# ------------------------------------------------------------ driver

def num(x):
    try:
        return float(x)
    except Exception:
        return None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def main():
    rows = list(csv.DictReader(open(TABLE), delimiter="\t"))
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, v4dirs = [], {}
    for r in rows:
        bd = r["board"]
        ds = [d / bd / "wd" for d in V4DIRS[r["set"]]]
        ds = [d for d in ds if (d / "placed.kicad_pcb").is_file()]
        v4dirs[bd] = ds
        hp = B / "pl" / bd / "reference.kicad_pcb"
        if hp.is_file():
            jobs.append({"key": bd + "|human", "path": str(hp)})
        if ds:
            jobs.append({"key": bd + "|v4", "path": str(ds[0] / "placed.kicad_pcb")})
    procs = []
    for i in range(4):
        jp, op = OUT / f"job{i}.json", OUT / f"dump{i}.json"
        jp.write_text(json.dumps(jobs[i::4]))
        procs.append((subprocess.Popen(["/usr/bin/python3", str(ROOT / "scripts/pool_pair_features_dump.py"),
                                        str(jp), str(op)]), op))
    dumps = {}
    for p, op in procs:
        p.wait(timeout=110)
        dumps.update(json.loads(op.read_text()))
    groups, feats, flags = [], [], {}
    for r in rows:
        bd = r["board"]
        oh = mean([num(r["open_ref_r1"]), num(r["open_ref_r2"])])
        o4 = mean([num(r["open_v4_a"]), num(r["open_v4_b"])])
        g = "H" if oh is not None and o4 is not None and oh < o4 else "N"
        groups.append({"board": bd, "class": r["reading"], "open_human": oh, "open_v4": o4, "group": g})
        fixed = {x["ref"] for x in json.loads((B / "pl" / bd / "fixed.json").read_text()).get("fixed", [])}
        opn = set()
        for d in v4dirs[bd]:
            dj = d / "routed_drc.json"
            if dj.is_file():
                opn |= open_nets_from_drc(json.loads(dj.read_text()))
        dh, d4 = dumps.get(bd + "|human"), dumps.get(bd + "|v4")
        row = {"board": bd, "group": g, "class": r["reading"], "p0_human": r["ref_p0"], "n_open_nets_v4": len(opn)}
        if dh and d4 and "error" not in dh and "error" not in d4:
            fh, fv = features(dh, fixed, opn), features(d4, fixed, opn)
            fl = {}
            for k in FEATS:
                row[k + "_human"], row[k + "_v4"] = fh[k], fv[k]
                fl[k] = direction(k, fh[k], fv[k])
            flags[bd] = (g, r["reading"], fl)
        else:
            row["error"] = "not measured"
        feats.append(row)
    cols = ["board", "group", "class", "p0_human", "n_open_nets_v4"] + [k + s for k in FEATS for s in ("_human", "_v4")]
    with open(OUT / "groups.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, ["board", "class", "open_human", "open_v4", "group"], delimiter="\t")
        w.writeheader()
        w.writerows(groups)
    with open(OUT / "features.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, cols + ["error"], delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(feats)
    nh = sum(1 for g in groups if g["group"] == "H")
    small = {b for b, (g, c, fl) in flags.items() if c in ("PLACEMENT-BOUND", "MIXED")}
    summ = {"informational": True, "H": nh, "N": len(groups) - nh, "measured": len(flags), "features": {}, "small5": {}}
    sep = []
    cnt = lambda xs: (sum(1 for x in xs if x), len([x for x in xs if x is not None]))
    for k in FEATS:
        hf = [fl[k] for b, (g, c, fl) in flags.items() if g == "H"]
        nf = [fl[k] for b, (g, c, fl) in flags.items() if g == "N"]
        s = separates(hf, nf)
        (hh, hn), (nh_, nn) = cnt(hf), cnt(nf)
        summ["features"][k] = {"H_hold": hh, "H_n": hn, "N_hold": nh_, "N_n": nn, "separates": s}
        if s:
            sep.append(k)
        sh, sn = cnt([fl[k] for b, (g, c, fl) in flags.items() if b in small])
        summ["small5"][k] = {"hold": sh, "n": sn}
    summ["word"] = ("SEPARATES: " + ", ".join(sep)) if sep else "NO-FEATURE"
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(summ["word"], "H", nh, "N", len(groups) - nh, "measured", len(flags))
    for k in FEATS:
        s = summ["features"][k]
        print(k, f"H {s['H_hold']} of {s['H_n']}, N {s['N_hold']} of {s['N_n']}; 5 boards {summ['small5'][k]['hold']} of {summ['small5'][k]['n']}")


if __name__ == "__main__":
    main()
