import json, re, os, sys, glob, importlib.util, collections, math
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
OUT = "runs/builder/e458"
os.makedirs(OUT, exist_ok=True)
_g = glob.glob("runs/fixtures/*leste*/raw.kicad_pcb")
BOARDS = {
    "karabas": dict(W="runs/builder/e453/c1/work/plain-karabas-nano_karabas-nano-revB", D="runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"),
    "aleste": dict(W="runs/builder/e329/U", D=_g[0] if _g else None),
}


def nm(s): return s.strip().strip('"')
def flip(pts): return [v if i % 2 == 0 else -v for i, v in enumerate(pts)]


def from_dsn(p):
    t = open(p).read(); t = t[t.index("(wiring"):]
    ws = []
    for m in re.finditer(r'\(wire \(path (\S+) (\S+)\s+([-\d.\s]+)\)\s*\(net ("[^"]*"|[^\s)]+)\)', t):
        ws.append((nm(m.group(4)), m.group(1), float(m.group(2)) / 1000, flip([float(x) / 1000 for x in m.group(3).split()])))
    return ws


def from_ses(p):
    t = open(p).read(); t = t[t.index("(network_out"):]
    ws = []
    for blk in re.split(r'\n\s+\(net ', t)[1:]:
        net = nm(blk.split("\n")[0])
        for m in re.finditer(r'\(path (\S+) (\S+)\s+([-\d.\s]+)\)', blk):
            ws.append((net, m.group(1), float(m.group(2)) / 10000, flip([float(x) / 10000 for x in m.group(3).split()])))
    return ws


def segs(ws):
    d = collections.defaultdict(list)
    for net, lay, wd, pts in ws:
        for i in range(0, len(pts) - 3, 2):
            d[net].append((lay, wd, pts[i], pts[i + 1], pts[i + 2], pts[i + 3]))
    return d


def sdist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def ccw(a, b, c): return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def inter(p1, p2, p3, p4):
    return ccw(p3, p4, p1) * ccw(p3, p4, p2) < 0 and ccw(p1, p2, p3) * ccw(p1, p2, p4) < 0


def segseg(s, t):
    a, b, c, d = s[:2], s[2:], t[:2], t[2:]
    if inter(a, b, c, d):
        return 0.0
    return min(sdist(a, c, d), sdist(b, c, d), sdist(c, a, b), sdist(d, a, b))


def run(name, cfg):
    W, D = cfg["W"], cfg["D"]
    F = W + "/fr-work/"
    inp = W + "/input.kicad_pcb"
    txt = open(inp).read()
    nets = {n: int(i) for i, n in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
    bi = A.parse_board(A.Path(inp))
    seg_in = A.ratsnest(bi, max_pads=5000)
    found = A.find_bundles(bi, inp, seg_in)
    stage = {"in": from_dsn(F + "board.dsn"), "out": from_ses(F + "board.ses")}
    rep = {}
    for k, ws in stage.items():
        add = []
        for net, lay, wd, pts in ws:
            if net not in nets:
                continue
            for i in range(0, len(pts) - 3, 2):
                add.append('(segment (start %.4f %.4f) (end %.4f %.4f) (width %.3f) (layer "%s") (net %d))' % (pts[i], pts[i + 1], pts[i + 2], pts[i + 3], wd, lay, nets[net]))
        p = "%s/%s_%s.kicad_pcb" % (OUT, name, k)
        open(p, "w").write(txt.rstrip().rstrip(")") + "\n" + "\n".join(add) + "\n)\n")
        r = A.bundles_only(inp, p, D)
        rep[k] = {"_tot": r.get("ours_mm")}
        for b in r["list"]:
            rep[k][(b["a"], b["b"], tuple(b.get("nets") or []))] = b
    S_in, S_out = segs(stage["in"]), segs(stage["out"])
    conns = [(s, bi["nets"][s[4]]) for s in seg_in]
    rows = []
    for f in found:
        key = (f["a"], f["b"], tuple(f.get("nets") or []))
        bin_ = rep["in"].get(key, {}); bout = rep["out"].get(key, {})
        pin, pout = bin_.get("ours_mm") or 0, bout.get("ours_mm") or 0
        if pin <= 0 and pout <= 0:
            continue
        lane = set(f["nets"])
        lanes = []
        cross_all = set(); cross_p1 = set()
        for n in f["nets"]:
            ls = S_in.get(n, [])
            mm_in = sum(math.dist(s[2:4], s[4:6]) for s in ls)
            mm_out = sum(math.dist(s[2:4], s[4:6]) for s in S_out.get(n, []))
            cs, cp = set(), set()
            for (cx1, cy1, cx2, cy2, ni), cn in conns:
                if cn in lane:
                    continue
                if any(inter((cx1, cy1), (cx2, cy2), s[2:4], s[4:6]) for s in ls):
                    cs.add((cn, round(cx1, 1), round(cy1, 1), round(cx2, 1), round(cy2, 1)))
            for on, os_ in S_out.items():
                if on in lane or on not in nets:
                    continue
                hit = False
                for s in ls:
                    for t in os_:
                        if t[0] == s[0] and segseg(s[2:], t[2:]) < (s[1] + t[1]) / 2 + 0.2:
                            hit = True; break
                    if hit:
                        break
                if hit:
                    cp.add(on)
            lanes.append({"net": n, "segs_in": len(ls), "layers": sorted({s[0] for s in ls}), "mm_in": round(mm_in, 1), "segs_out": len(S_out.get(n, [])), "mm_out": round(mm_out, 1), "straight_crossers": len(cs), "straight_nets": sorted({c[0] for c in cs}), "p1_nets": sorted(cp), "p1_route_crossers": len(cp)})
            cross_all |= {"%s@%s,%s-%s,%s" % c for c in cs}; cross_p1 |= cp
        rows.append({"bundle": f["a"] + "->" + f["b"], "n_lanes": len(f["nets"]), "sbs_in": pin, "sbs_out": pout, "designer": bin_.get("designer_mm"),
                     "crossers_straight": len(cross_all), "crossers_straight_nets": sorted({c.split("@")[0] for c in cross_all}), "crossers_p1_nets": sorted(cross_p1), "crossers_p1": len(cross_p1), "lanes": lanes})
    rows.sort(key=lambda r: -r["sbs_in"])
    return {"tot_in": rep["in"]["_tot"], "tot_out": rep["out"]["_tot"], "n_bundles": len(found), "rows": rows}


for n, c in BOARDS.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    r = run(n, c)
    json.dump(r, open("%s/table_%s.json" % (OUT, n), "w"), indent=1)
    print(n, r["tot_in"], r["tot_out"], r["n_bundles"])
    for x in r["rows"][:25]:
        print("  %-14s lanes %2d  in %7.1f out %7.1f  straight %3d  p1 %3d" % (x["bundle"], x["n_lanes"], x["sbs_in"], x["sbs_out"], x["crossers_straight"], x["crossers_p1"]))
