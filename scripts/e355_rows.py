"""E355: where designers put a bundle's via row. usage: e355_rows.py [workers] -> runs/builder/e355/{rows.jsonl,step1.txt}  (informational)
Row = 3+ distinct bundle nets with vias linked within 2.5 pitches (as E316). Distances from the bundle's pins; shape in the pin-row frame."""
import importlib.util, json, math, statistics, sys
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
OUT = Path("runs/builder/e355")
PC = Path.home() / "pcb-data/pcbench"


def shape(vs, pit, ux, uy):
    # frame: u along the pin row (ux,uy), v along the bundle direction
    pts = sorted(((x * ux + y * uy), (-x * uy + y * ux)) for x, y, *_ in vs)
    u = [p[0] for p in pts]
    v = [p[1] for p in pts]
    rv = max(v) - min(v)
    if rv <= 0.3 * pit:
        return "line"
    n = len(pts)
    mu, mv = sum(u) / n, sum(v) / n
    su = math.sqrt(sum((a - mu) ** 2 for a in u))
    sv = math.sqrt(sum((b - mv) ** 2 for b in v))
    if su > 1e-6 and sv > 1e-6 and abs(sum((a - mu) * (b - mv) for a, b in zip(u, v)) / (su * sv)) >= 0.9 and n >= 3:
        return "diagonal"
    lo, hi = min(v), max(v)
    a = [b for b in v if b - lo <= hi - b]
    c = [b for b in v if b - lo > hi - b]
    if a and c and (max(a) - min(a)) <= 0.4 * pit and (max(c) - min(c)) <= 0.4 * pit and rv <= 2.5 * pit:
        return "staggered"
    return "scattered"


def one(n):
    try:
        spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
        A = importlib.util.module_from_spec(spec)
        sys.modules["autopsy"] = A
        spec.loader.exec_module(A)
        inp = PC / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        found = [b for b in found if len(b["ends_a"]) >= 3 and len(b["nets"]) == len(b["ends_a"])]
        if not found:
            return n, []
        raw = A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n))
        vias_by, segs_by = {}, {}
        for v in raw["vias"]:
            if v[4]:
                vias_by.setdefault(raw["nets"][v[4]], []).append((v[0], v[1]))
        for t in raw["tracks"]:
            if t[6]:
                segs_by.setdefault(raw["nets"][t[6]], []).append(t)
        padxy = [(p[0], p[1], raw["nets"][p[7]] if p[7] else "") for p in raw["pads"]]
        out = []
        for b in found:
            w = len(b["ends_a"])
            ea, eb = b["ends_a"], b["ends_b"]

            def c(e):
                return (sum(p[0] for p in e) / w, sum(p[1] for p in e) / w)
            ca, cb = c(ea), c(eb)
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
                    if -0.05 <= t <= 1.05 and perp <= 0.3 * L + 3 * pit * w ** 0.5 + 3:
                        vs.append((v[0], v[1], k, t))
            par = list(range(len(vs)))

            def fd(x):
                while par[x] != x:
                    par[x] = par[par[x]]
                    x = par[x]
                return x
            for i in range(len(vs)):
                for j in range(i + 1, len(vs)):
                    if vs[i][2] != vs[j][2] and math.hypot(vs[i][0] - vs[j][0], vs[i][1] - vs[j][1]) <= 2.5 * pit:
                        par[fd(i)] = fd(j)
            comp = {}
            for i in range(len(vs)):
                comp.setdefault(fd(i), []).append(vs[i])
            pa = ea if len(ea) > 1 else eb
            dx, dy = pa[-1][0] - pa[0][0], pa[-1][1] - pa[0][1]
            dl = math.hypot(dx, dy) or 1.0
            pux, puy = dx / dl, dy / dl
            netset = set(b["nets"])
            pins = [(p[0], p[1]) for p in ea + eb]
            adjs = {}
            for g in comp.values():
                if len({x[2] for x in g}) < 3:
                    continue
                cx = sum(x[0] for x in g) / len(g)
                cy = sum(x[1] for x in g) / len(g)
                dmin = min(math.hypot(cx - px, cy - py) for px, py in pins)
                ta = math.hypot(cx - ca[0], cy - ca[1])
                tb = math.hypot(cx - cb[0], cy - cb[1])
                share = min(ta, tb) / L
                field = any(nm not in netset and math.hypot(x[0] - px, x[1] - py) <= 1.0
                            for x in g for px, py, nm in padxy)
                on_stub = 0
                for x in g:
                    net = b["nets"][x[2]]
                    if net not in adjs:
                        adj = {}
                        for t in segs_by.get(net, ()):
                            p1, p2 = (round(t[0], 3), round(t[1], 3)), (round(t[2], 3), round(t[3], 3))
                            adj.setdefault(p1, []).append(p2)
                            adj.setdefault(p2, []).append(p1)
                        adjs[net] = adj
                    adj = adjs[net]
                    starts = []
                    for px, py in pins:
                        if adj:
                            q = min(adj, key=lambda q: math.hypot(q[0] - px, q[1] - py))
                            if math.hypot(q[0] - px, q[1] - py) < 0.05:
                                starts.append(q)
                    dist = {s: 0 for s in starts}
                    dq = deque(starts)
                    while dq:
                        p = dq.popleft()
                        if dist[p] >= 2:
                            continue
                        for q in adj[p]:
                            if q not in dist:
                                dist[q] = dist[p] + 1
                                dq.append(q)
                    if any(abs(x[0] - q[0]) < 0.02 and abs(x[1] - q[1]) < 0.02 for q in dist):
                        on_stub += 1
                nn = []
                for i, x in enumerate(g):
                    d = [math.hypot(x[0] - y[0], x[1] - y[1]) for j, y in enumerate(g) if j != i and y[2] != x[2]]
                    if d:
                        nn.append(min(d))
                out.append({"board": n, "wires": w, "len": round(L, 1), "pit": round(pit, 2), "nvias": len(g),
                            "d_mm": round(dmin, 2), "share": round(share, 3), "field": int(field),
                            "shape": shape(g, pit, pux, puy),
                            "pitch_ratio": round(statistics.median(nn) / pit, 2) if nn else None,
                            "stub": on_stub, "at": [round(cx, 1), round(cy, 1)]})
        return n, out
    except Exception as e:
        return n, {"error": repr(e)[:200]}


def stats(rows, tag):
    if not rows:
        return "%s: no rows" % tag
    N = len(rows)
    sh = Counter(r["shape"] for r in rows)
    pr = [r["pitch_ratio"] for r in rows if r["pitch_ratio"]]
    sv = sum(r["stub"] for r in rows)
    tv = sum(r["nvias"] for r in rows)

    def w(m):
        return sum(1 for r in rows if r["d_mm"] <= m) / N
    return ("%s: rows %d on %d boards | within 1/3/5 mm %.2f/%.2f/%.2f | in pad field %.2f | shapes %s | median via pitch/pin pitch %.2f | vias on stub %.2f"
            % (tag, N, len({r["board"] for r in rows}), w(1), w(3), w(5), sum(r["field"] for r in rows) / N,
               {k: round(v / N, 2) for k, v in sh.most_common()}, statistics.median(pr) if pr else 0, sv / tv))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    lay = sorted({json.loads(l)["board"] for l in open("runs/builder/e346/lay/rows.jsonl") if l.strip()})
    sp = json.load(open("runs/builder/e076/splits.json"))

    def ok(n):
        return Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists() and (PC / n / "unrouted.kicad_pcb").exists()
    names = sorted({n for k in ("train", "val") for n in sp[k]} | set(lay))
    names = [n for n in names if ok(n)]
    with ProcessPoolExecutor(workers) as ex:
        res = dict(ex.map(one, names, chunksize=2))
    rows = [r for v in res.values() if isinstance(v, list) for r in v]
    with open(OUT / "rows.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    errs = sum(1 for v in res.values() if isinstance(v, dict))
    L = set(lay)
    lr = [r for r in rows if r["board"] in L]
    lines = ["boards ok %d (errors %d), lay boards %d with rows %d" % (len(names) - errs, errs, len(L), len({r["board"] for r in lr})),
             stats(rows, "POOLED"), stats(lr, "LAY")]
    for tag, rs in (("POOLED", rows), ("LAY", lr)):
        if rs:
            top = {k for k, _ in Counter(r["shape"] for r in rs).most_common(3)}
            f3 = sum(1 for r in rs if r["d_mm"] <= 3 and r["shape"] in top) / len(rs)
            sh3 = sum(1 for r in rs if r["d_mm"] <= 3) / len(rs)
            lines.append("gate %s: within 3 mm %.2f, within 3 mm and top-3 shapes %.2f -> %s" % (tag, sh3, f3, "TEMPLATE" if f3 >= 0.6 else "MODEL"))
    for r in sorted(lr or rows, key=lambda r: -r["nvias"])[:3]:
        lines.append("example: %s at %s, %d wires, %d vias, %.1f mm from pins (%.2f of %.0f mm), %s, field %d" % (
            r["board"], r["at"], r["wires"], r["nvias"], r["d_mm"], r["share"], r["len"], r["shape"], r["field"]))
    open(OUT / "step1.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(l[:400] for l in lines))
